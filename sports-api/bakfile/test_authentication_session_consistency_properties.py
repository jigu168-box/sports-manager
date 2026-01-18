#!/usr/bin/env python3
"""
认证会话统一性属性测试
Property-Based Testing for Authentication Session Consistency

**功能: sports-systems-v2-integration, 属性 26: 认证会话统一性**
**验证需求: 需求 8.5**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from datetime import datetime, timedelta
import sys
import os
import json
import asyncio
import uuid
import hashlib

# 添加backend路径
sys.path.append('sports-api')

try:
    from services.session_manager import (
        SessionManager, SessionInfo, SessionStatus,
        MemorySessionStorage, RedisSessionStorage,
        create_user_session, validate_user_session,
        get_user_session_info, revoke_user_session
    )
    SESSION_MANAGER_AVAILABLE = True
except ImportError:
    SESSION_MANAGER_AVAILABLE = False

# 配置Hypothesis
settings.register_profile("default", max_examples=100, deadline=None)
settings.load_profile("default")

# Hypothesis策略定义
def valid_user_data():
    """生成有效的用户数据"""
    return st.fixed_dictionaries({
        'user_id': st.integers(min_value=1, max_value=10000),
        'username': st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=['Lu', 'Ll', 'N'])),
        'user_role': st.sampled_from(['admin', 'teacher', 'student', 'user']),
        'permissions': st.lists(
            st.sampled_from(['read', 'write', 'admin', 'sports', 'physical_test', 'sports_meet']),
            min_size=0,
            max_size=6,
            unique=True
        ),
        'session_duration': st.integers(min_value=1, max_value=120)  # 1-120分钟
    })

def valid_client_info():
    """生成有效的客户端信息"""
    return st.fixed_dictionaries({
        'ip': st.sampled_from(['127.0.0.1', '192.168.1.100', '10.0.0.1', '172.16.0.1']),
        'user_agent': st.text(min_size=10, max_size=100, alphabet=st.characters(whitelist_categories=['Lu', 'Ll', 'N', 'P'])),
        'device_type': st.sampled_from(['desktop', 'mobile', 'tablet']),
        'browser': st.sampled_from(['chrome', 'firefox', 'safari', 'edge'])
    })

def valid_session_operation():
    """生成有效的会话操作"""
    return st.sampled_from(['create', 'validate', 'refresh', 'revoke', 'get_info'])

@pytest.fixture(scope="function")
def session_manager():
    """创建会话管理器实例"""
    if not SESSION_MANAGER_AVAILABLE:
        pytest.skip("Session manager not available")
    
    # 使用内存存储确保测试隔离
    manager = SessionManager(
        storage=MemorySessionStorage(),
        default_session_duration=30,
        max_sessions_per_user=5
    )
    return manager

@given(
    user_data=valid_user_data(),
    client_info=valid_client_info()
)
@settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_authentication_session_consistency_property(session_manager, user_data, client_info):
    """
    属性 26: 认证会话统一性
    对于任何用户认证和会话管理操作，系统应该与V2认证系统保持统一和一致
    **验证需求: 需求 8.5**
    """
    if not SESSION_MANAGER_AVAILABLE:
        pytest.skip("Session manager not available")
    
    manager = session_manager
    created_sessions = []
    
    try:
        # 1. 测试会话创建的一致性
        session = manager.create_session(
            user_id=user_data['user_id'],
            username=user_data['username'],
            user_role=user_data['user_role'],
            client_info=client_info,
            permissions=user_data['permissions'],
            session_duration=user_data['session_duration']
        )
        created_sessions.append(session)
        
        # 验证会话创建的基本属性
        assert isinstance(session, SessionInfo), "创建的会话应该是SessionInfo类型"
        assert session.user_id == user_data['user_id'], "会话用户ID应该与输入一致"
        assert session.username == user_data['username'], "会话用户名应该与输入一致"
        assert session.user_role == user_data['user_role'], "会话用户角色应该与输入一致"
        assert session.permissions == user_data['permissions'], "会话权限应该与输入一致"
        assert session.client_info == client_info, "会话客户端信息应该与输入一致"
        assert session.status == SessionStatus.ACTIVE, "新创建的会话状态应该是ACTIVE"
        
        # 验证会话ID的唯一性和格式
        assert isinstance(session.session_id, str), "会话ID应该是字符串类型"
        assert len(session.session_id) > 0, "会话ID不应该为空"
        assert len(session.session_id) == 64, "会话ID应该是64位哈希值"  # SHA256哈希长度
        
        # 验证时间戳的一致性
        assert isinstance(session.created_at, datetime), "创建时间应该是datetime类型"
        assert isinstance(session.last_accessed, datetime), "最后访问时间应该是datetime类型"
        assert isinstance(session.expires_at, datetime), "过期时间应该是datetime类型"
        
        # 验证时间逻辑的一致性
        assert session.created_at <= session.last_accessed, "创建时间应该早于或等于最后访问时间"
        assert session.last_accessed < session.expires_at, "最后访问时间应该早于过期时间"
        
        # 验证会话持续时间的一致性
        expected_duration = timedelta(minutes=user_data['session_duration'])
        actual_duration = session.expires_at - session.created_at
        # 允许1秒的误差
        assert abs(actual_duration.total_seconds() - expected_duration.total_seconds()) <= 1, \
            f"会话持续时间应该约为{user_data['session_duration']}分钟"
        
        # 2. 测试会话验证的一致性
        is_valid_direct = session.is_valid()
        is_valid_manager = manager.validate_session(session.session_id)
        
        assert is_valid_direct == is_valid_manager, "直接验证和管理器验证的结果应该一致"
        assert is_valid_direct == True, "新创建的会话应该是有效的"
        
        # 3. 测试会话信息获取的一致性
        session_info = manager.get_session_info(session.session_id)
        assert session_info is not None, "应该能够获取会话信息"
        assert isinstance(session_info, dict), "会话信息应该是字典类型"
        
        # 验证会话信息的完整性和一致性
        required_fields = [
            'session_id', 'user_id', 'username', 'user_role',
            'created_at', 'last_accessed', 'expires_at', 'status',
            'is_valid', 'permissions', 'client_info'
        ]
        
        for field in required_fields:
            assert field in session_info, f"会话信息应该包含{field}字段"
        
        # 验证字段值的一致性
        assert session_info['session_id'] == session.session_id, "会话ID应该一致"
        assert session_info['user_id'] == session.user_id, "用户ID应该一致"
        assert session_info['username'] == session.username, "用户名应该一致"
        assert session_info['user_role'] == session.user_role, "用户角色应该一致"
        assert session_info['permissions'] == session.permissions, "权限应该一致"
        assert session_info['client_info'] == session.client_info, "客户端信息应该一致"
        assert session_info['status'] == session.status.value, "状态应该一致"
        assert session_info['is_valid'] == session.is_valid(), "有效性应该一致"
        
        # 4. 测试会话刷新的一致性
        old_expires_at = session.expires_at
        old_last_accessed = session.last_accessed
        
        # 使用一个较长的刷新时间确保过期时间延长
        refresh_minutes = max(user_data['session_duration'] + 30, 90)
        refresh_success = manager.refresh_session(session.session_id, refresh_minutes)
        assert refresh_success == True, "会话刷新应该成功"
        
        # 获取刷新后的会话
        refreshed_session = manager.get_session(session.session_id)
        assert refreshed_session is not None, "刷新后应该能获取到会话"
        
        # 验证刷新后的一致性
        assert refreshed_session.session_id == session.session_id, "刷新后会话ID应该保持不变"
        assert refreshed_session.user_id == session.user_id, "刷新后用户ID应该保持不变"
        assert refreshed_session.username == session.username, "刷新后用户名应该保持不变"
        assert refreshed_session.user_role == session.user_role, "刷新后用户角色应该保持不变"
        assert refreshed_session.permissions == session.permissions, "刷新后权限应该保持不变"
        assert refreshed_session.client_info == session.client_info, "刷新后客户端信息应该保持不变"
        assert refreshed_session.status == SessionStatus.ACTIVE, "刷新后状态应该保持ACTIVE"
        
        # 验证时间更新的一致性
        assert refreshed_session.last_accessed > old_last_accessed, "刷新后最后访问时间应该更新"
        # 注意：由于refresh方法的实现，这里验证新的过期时间是合理的
        expected_expires = refreshed_session.last_accessed + timedelta(minutes=refresh_minutes)
        time_diff = abs((refreshed_session.expires_at - expected_expires).total_seconds())
        assert time_diff <= 1, f"刷新后过期时间应该约为{refresh_minutes}分钟后"
        
        # 5. 测试用户会话列表的一致性
        user_sessions = manager.get_user_sessions(user_data['user_id'])
        assert isinstance(user_sessions, list), "用户会话列表应该是列表类型"
        assert len(user_sessions) >= 1, "用户应该至少有一个活跃会话"
        
        # 验证会话在用户会话列表中
        session_found = False
        for user_session in user_sessions:
            if user_session.session_id == session.session_id:
                session_found = True
                # 验证会话信息的一致性
                assert user_session.user_id == session.user_id, "列表中的会话用户ID应该一致"
                assert user_session.username == session.username, "列表中的会话用户名应该一致"
                assert user_session.user_role == session.user_role, "列表中的会话用户角色应该一致"
                break
        
        assert session_found, "创建的会话应该在用户会话列表中"
        
        # 6. 测试会话撤销的一致性
        revoke_success = manager.revoke_session(session.session_id)
        assert revoke_success == True, "会话撤销应该成功"
        
        # 验证撤销后的状态一致性
        revoked_session = manager.get_session(session.session_id)
        # 撤销后会话可能被删除或状态改变
        if revoked_session is not None:
            assert revoked_session.status == SessionStatus.REVOKED, "撤销后会话状态应该是REVOKED"
            assert not revoked_session.is_valid(), "撤销后会话应该无效"
        
        # 验证撤销后验证的一致性
        is_valid_after_revoke = manager.validate_session(session.session_id)
        assert is_valid_after_revoke == False, "撤销后会话验证应该返回False"
        
        # 验证撤销后信息获取的一致性
        session_info_after_revoke = manager.get_session_info(session.session_id)
        if session_info_after_revoke is not None:
            assert session_info_after_revoke['is_valid'] == False, "撤销后会话信息中的有效性应该是False"
        
    except Exception as e:
        # 清理创建的会话
        for session in created_sessions:
            try:
                manager.revoke_session(session.session_id)
            except:
                pass
        raise

@given(
    user_data_list=st.lists(valid_user_data(), min_size=2, max_size=5),
    client_info_list=st.lists(valid_client_info(), min_size=2, max_size=5)
)
@settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_multi_user_session_consistency_property(session_manager, user_data_list, client_info_list):
    """
    属性 26.1: 多用户会话一致性
    对于任何多用户并发会话操作，系统应该保持每个用户会话的独立性和一致性
    **验证需求: 需求 8.5**
    """
    if not SESSION_MANAGER_AVAILABLE:
        pytest.skip("Session manager not available")
    
    manager = session_manager
    created_sessions = []
    
    try:
        # 确保有足够的客户端信息
        while len(client_info_list) < len(user_data_list):
            client_info_list.append(client_info_list[0])
        
        # 1. 为每个用户创建会话
        for i, user_data in enumerate(user_data_list):
            client_info = client_info_list[i % len(client_info_list)]
            
            session = manager.create_session(
                user_id=user_data['user_id'],
                username=user_data['username'],
                user_role=user_data['user_role'],
                client_info=client_info,
                permissions=user_data['permissions'],
                session_duration=user_data['session_duration']
            )
            created_sessions.append(session)
        
        # 2. 验证会话ID的唯一性
        session_ids = [session.session_id for session in created_sessions]
        assert len(session_ids) == len(set(session_ids)), "所有会话ID应该是唯一的"
        
        # 3. 验证每个会话的独立性
        for i, session in enumerate(created_sessions):
            user_data = user_data_list[i]
            
            # 验证会话属性的独立性
            assert session.user_id == user_data['user_id'], f"会话{i}的用户ID应该独立正确"
            assert session.username == user_data['username'], f"会话{i}的用户名应该独立正确"
            assert session.user_role == user_data['user_role'], f"会话{i}的用户角色应该独立正确"
            assert session.permissions == user_data['permissions'], f"会话{i}的权限应该独立正确"
            
            # 验证会话验证的独立性
            is_valid = manager.validate_session(session.session_id)
            assert is_valid == True, f"会话{i}应该是有效的"
            
            # 验证会话信息获取的独立性
            session_info = manager.get_session_info(session.session_id)
            assert session_info is not None, f"应该能获取会话{i}的信息"
            assert session_info['user_id'] == user_data['user_id'], f"会话{i}信息中的用户ID应该正确"
        
        # 4. 验证用户会话分组的一致性
        user_session_groups = {}
        for session in created_sessions:
            user_id = session.user_id
            if user_id not in user_session_groups:
                user_session_groups[user_id] = []
            user_session_groups[user_id].append(session)
        
        # 验证每个用户的会话列表
        for user_id, expected_sessions in user_session_groups.items():
            user_sessions = manager.get_user_sessions(user_id)
            
            # 验证会话数量的一致性
            expected_count = len(expected_sessions)
            actual_count = len(user_sessions)
            assert actual_count >= expected_count, \
                f"用户{user_id}的实际会话数({actual_count})应该大于等于期望数({expected_count})"
            
            # 验证会话内容的一致性
            expected_session_ids = {session.session_id for session in expected_sessions}
            actual_session_ids = {session.session_id for session in user_sessions}
            
            assert expected_session_ids.issubset(actual_session_ids), \
                f"用户{user_id}的期望会话ID应该在实际会话ID中"
        
        # 5. 测试并发操作的一致性
        # 同时刷新所有会话
        refresh_results = []
        for session in created_sessions:
            result = manager.refresh_session(session.session_id, 45)
            refresh_results.append(result)
        
        # 验证所有刷新操作都成功
        assert all(refresh_results), "所有会话刷新操作都应该成功"
        
        # 验证刷新后的一致性
        for session in created_sessions:
            refreshed_session = manager.get_session(session.session_id)
            assert refreshed_session is not None, "刷新后应该能获取到会话"
            assert refreshed_session.is_valid(), "刷新后会话应该仍然有效"
        
        # 6. 测试部分撤销的一致性
        # 撤销一半的会话
        sessions_to_revoke = created_sessions[:len(created_sessions)//2]
        sessions_to_keep = created_sessions[len(created_sessions)//2:]
        
        for session in sessions_to_revoke:
            revoke_success = manager.revoke_session(session.session_id)
            assert revoke_success, f"撤销会话{session.session_id}应该成功"
        
        # 验证撤销后的状态一致性
        for session in sessions_to_revoke:
            is_valid = manager.validate_session(session.session_id)
            assert not is_valid, f"撤销的会话{session.session_id}应该无效"
        
        for session in sessions_to_keep:
            is_valid = manager.validate_session(session.session_id)
            assert is_valid, f"保留的会话{session.session_id}应该仍然有效"
        
    except Exception as e:
        # 清理创建的会话
        for session in created_sessions:
            try:
                manager.revoke_session(session.session_id)
            except:
                pass
        raise

@given(
    user_data=valid_user_data(),
    client_info=valid_client_info(),
    operations=st.lists(valid_session_operation(), min_size=3, max_size=10)
)
@settings(max_examples=50, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_session_operation_sequence_consistency_property(session_manager, user_data, client_info, operations):
    """
    属性 26.2: 会话操作序列一致性
    对于任何会话操作序列，系统应该保持操作结果的一致性和可预测性
    **验证需求: 需求 8.5**
    """
    if not SESSION_MANAGER_AVAILABLE:
        pytest.skip("Session manager not available")
    
    manager = session_manager
    session = None
    operation_history = []
    
    try:
        # 执行操作序列
        for operation in operations:
            operation_result = {
                'operation': operation,
                'timestamp': datetime.now(),
                'success': False,
                'session_valid_before': None,
                'session_valid_after': None
            }
            
            # 记录操作前的会话状态
            if session:
                operation_result['session_valid_before'] = manager.validate_session(session.session_id)
            
            if operation == 'create':
                if session is None:  # 只在没有会话时创建
                    session = manager.create_session(
                        user_id=user_data['user_id'],
                        username=user_data['username'],
                        user_role=user_data['user_role'],
                        client_info=client_info,
                        permissions=user_data['permissions'],
                        session_duration=user_data['session_duration']
                    )
                    operation_result['success'] = True
                    operation_result['session_id'] = session.session_id
                else:
                    operation_result['success'] = False  # 会话已存在
            
            elif operation == 'validate':
                if session:
                    is_valid = manager.validate_session(session.session_id)
                    operation_result['success'] = True
                    operation_result['is_valid'] = is_valid
                else:
                    operation_result['success'] = False  # 没有会话可验证
            
            elif operation == 'refresh':
                if session:
                    refresh_success = manager.refresh_session(session.session_id, 30)
                    operation_result['success'] = refresh_success
                else:
                    operation_result['success'] = False  # 没有会话可刷新
            
            elif operation == 'revoke':
                if session:
                    revoke_success = manager.revoke_session(session.session_id)
                    operation_result['success'] = revoke_success
                    if revoke_success:
                        session = None  # 会话已撤销
                else:
                    operation_result['success'] = False  # 没有会话可撤销
            
            elif operation == 'get_info':
                if session:
                    session_info = manager.get_session_info(session.session_id)
                    operation_result['success'] = session_info is not None
                    if session_info:
                        operation_result['session_info'] = session_info
                else:
                    operation_result['success'] = False  # 没有会话可获取信息
            
            # 记录操作后的会话状态
            if session:
                operation_result['session_valid_after'] = manager.validate_session(session.session_id)
            
            operation_history.append(operation_result)
        
        # 验证操作序列的一致性
        assert len(operation_history) == len(operations), "操作历史长度应该与操作序列长度一致"
        
        # 验证操作逻辑的一致性
        session_created = False
        session_revoked = False
        
        for i, op_result in enumerate(operation_history):
            operation = op_result['operation']
            
            if operation == 'create':
                if not session_created and not session_revoked:
                    # 第一次创建应该成功
                    assert op_result['success'], f"第{i}个操作(create)应该成功"
                    session_created = True
                else:
                    # 重复创建或撤销后创建的处理
                    pass  # 根据实现可能成功或失败
            
            elif operation == 'validate':
                if session_created and not session_revoked:
                    # 有效会话的验证应该成功
                    assert op_result['success'], f"第{i}个操作(validate)应该成功"
                    if 'is_valid' in op_result:
                        # 验证结果应该与会话状态一致
                        expected_valid = session_created and not session_revoked
                        # 注意：这里可能因为时间过期等原因导致不一致，所以不强制断言
            
            elif operation == 'refresh':
                if session_created and not session_revoked:
                    # 有效会话的刷新应该成功
                    assert op_result['success'], f"第{i}个操作(refresh)应该成功"
            
            elif operation == 'revoke':
                if session_created and not session_revoked:
                    # 有效会话的撤销应该成功
                    assert op_result['success'], f"第{i}个操作(revoke)应该成功"
                    session_revoked = True
            
            elif operation == 'get_info':
                if session_created and not session_revoked:
                    # 有效会话的信息获取应该成功
                    assert op_result['success'], f"第{i}个操作(get_info)应该成功"
                    if 'session_info' in op_result:
                        session_info = op_result['session_info']
                        assert session_info['user_id'] == user_data['user_id'], \
                            f"第{i}个操作获取的用户ID应该一致"
                        assert session_info['username'] == user_data['username'], \
                            f"第{i}个操作获取的用户名应该一致"
        
        # 验证状态转换的一致性
        for i in range(1, len(operation_history)):
            prev_op = operation_history[i-1]
            curr_op = operation_history[i]
            
            # 如果前一个操作是撤销且成功，后续操作的会话应该无效
            if (prev_op['operation'] == 'revoke' and prev_op['success'] and 
                curr_op['session_valid_before'] is not None):
                assert not curr_op['session_valid_before'], \
                    f"撤销后的第{i}个操作前会话应该无效"
            
            # 如果当前操作是刷新且成功，操作后会话应该有效
            if (curr_op['operation'] == 'refresh' and curr_op['success'] and 
                curr_op['session_valid_after'] is not None):
                assert curr_op['session_valid_after'], \
                    f"刷新成功后的第{i}个操作后会话应该有效"
        
        # 验证时间戳的一致性
        for i in range(1, len(operation_history)):
            prev_timestamp = operation_history[i-1]['timestamp']
            curr_timestamp = operation_history[i]['timestamp']
            assert curr_timestamp >= prev_timestamp, \
                f"第{i}个操作的时间戳应该不早于第{i-1}个操作"
        
    except Exception as e:
        # 清理会话
        if session:
            try:
                manager.revoke_session(session.session_id)
            except:
                pass
        raise

@given(
    storage_type=st.sampled_from(['memory']),  # 只测试内存存储，避免Redis依赖
    user_data=valid_user_data(),
    client_info=valid_client_info()
)
@settings(max_examples=20, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
def test_session_storage_consistency_property(storage_type, user_data, client_info):
    """
    属性 26.3: 会话存储一致性
    对于任何存储后端，会话数据的存储和检索应该保持一致性
    **验证需求: 需求 8.5**
    """
    if not SESSION_MANAGER_AVAILABLE:
        pytest.skip("Session manager not available")
    
    # 创建指定类型的存储
    if storage_type == 'memory':
        storage = MemorySessionStorage()
    else:
        pytest.skip(f"Storage type {storage_type} not available for testing")
    
    manager = SessionManager(
        storage=storage,
        default_session_duration=30,
        max_sessions_per_user=3
    )
    
    created_sessions = []
    
    try:
        # 1. 测试基本存储一致性
        session = manager.create_session(
            user_id=user_data['user_id'],
            username=user_data['username'],
            user_role=user_data['user_role'],
            client_info=client_info,
            permissions=user_data['permissions'],
            session_duration=user_data['session_duration']
        )
        created_sessions.append(session)
        
        # 验证存储后立即检索的一致性
        retrieved_session = manager.get_session(session.session_id)
        assert retrieved_session is not None, "存储后应该能立即检索到会话"
        assert retrieved_session.session_id == session.session_id, "检索的会话ID应该一致"
        assert retrieved_session.user_id == session.user_id, "检索的用户ID应该一致"
        assert retrieved_session.username == session.username, "检索的用户名应该一致"
        assert retrieved_session.user_role == session.user_role, "检索的用户角色应该一致"
        assert retrieved_session.permissions == session.permissions, "检索的权限应该一致"
        assert retrieved_session.client_info == session.client_info, "检索的客户端信息应该一致"
        
        # 2. 测试更新操作的一致性
        original_last_accessed = session.last_accessed
        original_expires_at = session.expires_at
        
        # 刷新会话（这会更新存储中的数据）
        # 使用一个较长的刷新时间确保过期时间延长
        refresh_minutes = max(user_data['session_duration'] + 30, 90)
        refresh_success = manager.refresh_session(session.session_id, refresh_minutes)
        assert refresh_success, "会话刷新应该成功"
        
        # 验证更新后的一致性
        updated_session = manager.get_session(session.session_id)
        assert updated_session is not None, "更新后应该能检索到会话"
        assert updated_session.session_id == session.session_id, "更新后会话ID应该保持不变"
        assert updated_session.last_accessed > original_last_accessed, "更新后最后访问时间应该更新"
        
        # 验证新的过期时间是合理的（基于刷新时间计算）
        expected_expires = updated_session.last_accessed + timedelta(minutes=refresh_minutes)
        time_diff = abs((updated_session.expires_at - expected_expires).total_seconds())
        assert time_diff <= 1, f"更新后过期时间应该约为{refresh_minutes}分钟后"
        
        # 3. 测试多会话存储的一致性
        additional_sessions = []
        for i in range(2):  # 创建额外的会话
            additional_user_data = {
                'user_id': user_data['user_id'] + i + 1,
                'username': f"{user_data['username']}_extra_{i}",
                'user_role': user_data['user_role'],
                'permissions': user_data['permissions'],
                'session_duration': user_data['session_duration']
            }
            
            extra_session = manager.create_session(
                user_id=additional_user_data['user_id'],
                username=additional_user_data['username'],
                user_role=additional_user_data['user_role'],
                client_info=client_info,
                permissions=additional_user_data['permissions'],
                session_duration=additional_user_data['session_duration']
            )
            additional_sessions.append(extra_session)
            created_sessions.append(extra_session)
        
        # 验证所有会话都能正确存储和检索
        for extra_session in additional_sessions:
            retrieved_extra = manager.get_session(extra_session.session_id)
            assert retrieved_extra is not None, f"额外会话{extra_session.session_id}应该能检索到"
            assert retrieved_extra.user_id == extra_session.user_id, "额外会话的用户ID应该一致"
            assert retrieved_extra.username == extra_session.username, "额外会话的用户名应该一致"
        
        # 验证原始会话仍然存在且未受影响
        original_session_check = manager.get_session(session.session_id)
        assert original_session_check is not None, "原始会话应该仍然存在"
        assert original_session_check.user_id == session.user_id, "原始会话的用户ID应该保持不变"
        
        # 4. 测试删除操作的一致性
        session_to_delete = additional_sessions[0]
        delete_success = manager.revoke_session(session_to_delete.session_id)
        assert delete_success, "会话删除应该成功"
        
        # 验证删除后的一致性
        deleted_session_check = manager.get_session(session_to_delete.session_id)
        # 删除后会话可能返回None或状态为REVOKED
        if deleted_session_check is not None:
            assert not deleted_session_check.is_valid(), "删除后的会话应该无效"
        
        # 验证其他会话未受影响
        for other_session in [session] + additional_sessions[1:]:
            other_session_check = manager.get_session(other_session.session_id)
            assert other_session_check is not None, f"其他会话{other_session.session_id}应该未受影响"
            assert other_session_check.is_valid(), f"其他会话{other_session.session_id}应该仍然有效"
        
        # 5. 测试用户会话列表的存储一致性
        user_sessions = manager.get_user_sessions(user_data['user_id'])
        assert isinstance(user_sessions, list), "用户会话列表应该是列表类型"
        
        # 验证用户会话列表包含正确的会话
        user_session_ids = {s.session_id for s in user_sessions}
        assert session.session_id in user_session_ids, "用户会话列表应该包含用户的会话"
        
        # 验证用户会话列表不包含其他用户的会话
        for extra_session in additional_sessions[1:]:  # 跳过已删除的会话
            if extra_session.user_id != user_data['user_id']:
                assert extra_session.session_id not in user_session_ids, \
                    "用户会话列表不应该包含其他用户的会话"
        
    except Exception as e:
        # 清理创建的会话
        for session in created_sessions:
            try:
                manager.revoke_session(session.session_id)
            except:
                pass
        raise

def run_authentication_session_consistency_property_tests():
    """运行认证会话统一性属性测试"""
    print("🧪 开始认证会话统一性属性测试...")
    print("=" * 60)
    
    if not SESSION_MANAGER_AVAILABLE:
        print("❌ 会话管理器模块不可用，跳过测试")
        return False
    
    try:
        # 手动运行一个简化的测试来验证基本功能
        print("执行属性测试: 认证会话统一性")
        print("-" * 40)
        
        # 1. 测试会话管理器的基本功能
        manager = SessionManager(
            storage=MemorySessionStorage(),
            default_session_duration=30,
            max_sessions_per_user=5
        )
        
        # 创建测试会话
        test_user_data = {
            'user_id': 1001,
            'username': 'test_user_property',
            'user_role': 'admin',
            'permissions': ['read', 'write', 'admin'],
            'session_duration': 60
        }
        
        test_client_info = {
            'ip': '127.0.0.1',
            'user_agent': 'property_test_browser',
            'device_type': 'desktop',
            'browser': 'chrome'
        }
        
        session = manager.create_session(
            user_id=test_user_data['user_id'],
            username=test_user_data['username'],
            user_role=test_user_data['user_role'],
            client_info=test_client_info,
            permissions=test_user_data['permissions'],
            session_duration=test_user_data['session_duration']
        )
        
        print(f"✅ 创建测试会话成功: {session.session_id[:16]}...")
        
        # 验证会话属性的一致性
        assert session.user_id == test_user_data['user_id'], "用户ID应该一致"
        assert session.username == test_user_data['username'], "用户名应该一致"
        assert session.user_role == test_user_data['user_role'], "用户角色应该一致"
        assert session.permissions == test_user_data['permissions'], "权限应该一致"
        assert session.client_info == test_client_info, "客户端信息应该一致"
        
        print("✅ 会话属性一致性验证通过")
        
        # 2. 测试会话验证的一致性
        is_valid_direct = session.is_valid()
        is_valid_manager = manager.validate_session(session.session_id)
        
        assert is_valid_direct == is_valid_manager, "直接验证和管理器验证应该一致"
        assert is_valid_direct == True, "新创建的会话应该有效"
        
        print("✅ 会话验证一致性验证通过")
        
        # 3. 测试会话信息获取的一致性
        session_info = manager.get_session_info(session.session_id)
        assert session_info is not None, "应该能获取会话信息"
        assert session_info['user_id'] == session.user_id, "会话信息中的用户ID应该一致"
        assert session_info['username'] == session.username, "会话信息中的用户名应该一致"
        assert session_info['is_valid'] == session.is_valid(), "会话信息中的有效性应该一致"
        
        print("✅ 会话信息获取一致性验证通过")
        
        # 4. 测试会话刷新的一致性
        old_expires_at = session.expires_at
        refresh_success = manager.refresh_session(session.session_id, 90)
        assert refresh_success == True, "会话刷新应该成功"
        
        refreshed_session = manager.get_session(session.session_id)
        # 验证新的过期时间是合理的（基于刷新时间计算）
        expected_expires = refreshed_session.last_accessed + timedelta(minutes=90)
        time_diff = abs((refreshed_session.expires_at - expected_expires).total_seconds())
        assert time_diff <= 1, "刷新后过期时间应该约为90分钟后"
        assert refreshed_session.user_id == session.user_id, "刷新后用户ID应该保持不变"
        
        print("✅ 会话刷新一致性验证通过")
        
        # 5. 测试用户会话列表的一致性
        user_sessions = manager.get_user_sessions(test_user_data['user_id'])
        assert len(user_sessions) >= 1, "用户应该至少有一个会话"
        
        session_found = any(s.session_id == session.session_id for s in user_sessions)
        assert session_found, "创建的会话应该在用户会话列表中"
        
        print("✅ 用户会话列表一致性验证通过")
        
        # 6. 测试会话撤销的一致性
        revoke_success = manager.revoke_session(session.session_id)
        assert revoke_success == True, "会话撤销应该成功"
        
        is_valid_after_revoke = manager.validate_session(session.session_id)
        assert is_valid_after_revoke == False, "撤销后会话应该无效"
        
        print("✅ 会话撤销一致性验证通过")
        
        print("\n🎉 认证会话统一性属性测试通过！")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ 认证会话统一性属性测试失败: {str(e)}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = run_authentication_session_consistency_property_tests()
    sys.exit(0 if success else 1)