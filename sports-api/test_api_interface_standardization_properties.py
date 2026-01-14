#!/usr/bin/env python3
"""
API接口标准化属性测试
属性 25: API接口标准化
验证需求: 需求 8.4

测试对外提供的API接口是否遵循V2标准化格式，确保：
1. 响应格式的标准化和一致性
2. API版本管理的正确性
3. 错误处理的标准化
4. 分页响应的规范性
5. 接口文档和示例的完整性
6. 其他系统的标准化调用支持
"""

import sys
import os
import json
import requests
import tempfile
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Union
from urllib.parse import urljoin

# 添加backend路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(os.path.dirname(__file__))

try:
    from hypothesis import given, strategies as st, settings, assume, example
    from hypothesis.stateful import RuleBasedStateMachine, Bundle, rule, initialize, invariant
    import pytest
    
    # 导入API标准化相关模块
    from routes.v2.api_standards import (
        StandardResponse, StandardErrorResponse, PaginatedResponse,
        APIVersion, success_response, error_response, paginated_response
    )
    
    print("✅ 成功导入所需模块")
except ImportError as e:
    print(f"❌ 导入失败: {e}")
    print("请安装必要的依赖: pip install hypothesis pytest requests")
    sys.exit(1)

# 测试数据生成策略

@st.composite
def api_response_data_strategy(draw):
    """生成API响应数据策略"""
    return draw(st.one_of(
        st.none(),
        st.text(min_size=0, max_size=100),
        st.integers(min_value=-1000, max_value=1000),
        st.floats(allow_nan=False, allow_infinity=False),
        st.booleans(),
        st.lists(st.text(min_size=1, max_size=20), min_size=0, max_size=10),
        st.dictionaries(
            st.text(min_size=1, max_size=20, alphabet='abcdefghijklmnopqrstuvwxyz_'),
            st.one_of(st.text(min_size=0, max_size=50), st.integers(min_value=0, max_value=1000)),
            min_size=0, max_size=5
        )
    ))

@st.composite
def api_version_strategy(draw):
    """生成API版本策略"""
    return draw(st.sampled_from(["1.0", "2.0", "3.0", "invalid", ""]))

@st.composite
def pagination_params_strategy(draw):
    """生成分页参数策略"""
    total = draw(st.integers(min_value=0, max_value=1000))
    page = draw(st.integers(min_value=1, max_value=max(1, (total // 10) + 1)))
    page_size = draw(st.integers(min_value=1, max_value=100))
    
    # 计算实际数据量
    start_index = (page - 1) * page_size
    actual_data_size = min(page_size, max(0, total - start_index))
    
    data = draw(st.lists(
        st.dictionaries(
            st.text(min_size=1, max_size=10, alphabet='abcdefghijklmnopqrstuvwxyz'),
            st.integers(min_value=1, max_value=1000),
            min_size=1, max_size=3
        ),
        min_size=actual_data_size, max_size=actual_data_size
    ))
    
    return {
        'data': data,
        'total': total,
        'page': page,
        'page_size': page_size
    }

@st.composite
def error_details_strategy(draw):
    """生成错误详情策略"""
    return draw(st.one_of(
        st.none(),
        st.dictionaries(
            st.text(min_size=1, max_size=20, alphabet='abcdefghijklmnopqrstuvwxyz_'),
            st.one_of(st.text(min_size=1, max_size=50), st.integers(min_value=0, max_value=1000)),
            min_size=0, max_size=5
        )
    ))

class APIStandardizationValidator:
    """API标准化验证器"""
    
    REQUIRED_RESPONSE_FIELDS = ['success', 'timestamp', 'version']
    REQUIRED_ERROR_FIELDS = ['success', 'error', 'timestamp', 'version']
    REQUIRED_PAGINATION_FIELDS = ['success', 'data', 'pagination', 'timestamp', 'version']
    
    @staticmethod
    def validate_standard_response(response_data: Dict[str, Any]) -> bool:
        """验证标准响应格式"""
        if not isinstance(response_data, dict):
            return False
        
        # 检查必需字段
        for field in APIStandardizationValidator.REQUIRED_RESPONSE_FIELDS:
            if field not in response_data:
                print(f"缺少必需字段: {field}")
                return False
        
        # 验证字段类型
        if not isinstance(response_data.get('success'), bool):
            print(f"success字段类型错误: {type(response_data.get('success'))}")
            return False
        
        if not isinstance(response_data.get('version'), str):
            print(f"version字段类型错误: {type(response_data.get('version'))}")
            return False
        
        # 验证时间戳格式
        timestamp = response_data.get('timestamp')
        if not isinstance(timestamp, str):
            print(f"timestamp字段类型错误: {type(timestamp)}")
            return False
        
        try:
            datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except (ValueError, AttributeError):
            print(f"timestamp格式错误: {timestamp}")
            return False
        
        return True
    
    @staticmethod
    def validate_error_response(response_data: Dict[str, Any]) -> bool:
        """验证错误响应格式"""
        if not isinstance(response_data, dict):
            return False
        
        # 检查必需字段
        for field in APIStandardizationValidator.REQUIRED_ERROR_FIELDS:
            if field not in response_data:
                print(f"错误响应缺少必需字段: {field}")
                return False
        
        # 验证success字段应为False
        if response_data.get('success') is not False:
            print(f"错误响应success字段应为False: {response_data.get('success')}")
            return False
        
        # 验证error字段
        if not isinstance(response_data.get('error'), str) or not response_data.get('error'):
            print(f"error字段应为非空字符串: {response_data.get('error')}")
            return False
        
        return APIStandardizationValidator.validate_standard_response(response_data)
    
    @staticmethod
    def validate_paginated_response(response_data: Dict[str, Any]) -> bool:
        """验证分页响应格式"""
        if not isinstance(response_data, dict):
            return False
        
        # 检查必需字段
        for field in APIStandardizationValidator.REQUIRED_PAGINATION_FIELDS:
            if field not in response_data:
                print(f"分页响应缺少必需字段: {field}")
                return False
        
        # 验证data字段
        if not isinstance(response_data.get('data'), list):
            print(f"data字段应为列表: {type(response_data.get('data'))}")
            return False
        
        # 验证pagination字段
        pagination = response_data.get('pagination')
        if not isinstance(pagination, dict):
            print(f"pagination字段应为字典: {type(pagination)}")
            return False
        
        required_pagination_fields = ['total', 'page', 'page_size', 'total_pages', 'has_next', 'has_prev']
        for field in required_pagination_fields:
            if field not in pagination:
                print(f"pagination缺少必需字段: {field}")
                return False
        
        # 验证分页字段类型
        if not isinstance(pagination.get('total'), int) or pagination.get('total') < 0:
            print(f"total应为非负整数: {pagination.get('total')}")
            return False
        
        if not isinstance(pagination.get('page'), int) or pagination.get('page') < 1:
            print(f"page应为正整数: {pagination.get('page')}")
            return False
        
        if not isinstance(pagination.get('page_size'), int) or pagination.get('page_size') < 1:
            print(f"page_size应为正整数: {pagination.get('page_size')}")
            return False
        
        if not isinstance(pagination.get('has_next'), bool):
            print(f"has_next应为布尔值: {type(pagination.get('has_next'))}")
            return False
        
        if not isinstance(pagination.get('has_prev'), bool):
            print(f"has_prev应为布尔值: {type(pagination.get('has_prev'))}")
            return False
        
        return APIStandardizationValidator.validate_standard_response(response_data)
    
    @staticmethod
    def validate_api_version(version: str) -> bool:
        """验证API版本"""
        return APIVersion.is_supported(version)
    
    @staticmethod
    def validate_response_consistency(responses: List[Dict[str, Any]]) -> bool:
        """验证多个响应的一致性"""
        if not responses:
            return True
        
        # 检查所有响应是否具有相同的版本
        versions = set(r.get('version') for r in responses if isinstance(r, dict))
        if len(versions) > 1:
            print(f"响应版本不一致: {versions}")
            return False
        
        # 检查所有响应是否具有相同的基本结构
        first_response = responses[0]
        if not isinstance(first_response, dict):
            return False
        
        first_keys = set(first_response.keys())
        for response in responses[1:]:
            if not isinstance(response, dict):
                print("响应类型不一致")
                return False
            
            response_keys = set(response.keys())
            if first_keys != response_keys:
                print(f"响应结构不一致: {first_keys} vs {response_keys}")
                return False
        
        return True

# 基于属性的测试函数

@given(data=api_response_data_strategy(), message=st.text(min_size=0, max_size=100))
@settings(max_examples=100, deadline=5000)
def test_standard_response_format_property(data, message):
    """
    属性测试：标准响应格式一致性
    
    对于任何数据和消息，标准响应应该遵循V2格式规范
    """
    # 创建标准响应
    response = success_response(data=data, message=message)
    
    # 转换为字典进行验证
    response_dict = response.dict() if hasattr(response, 'dict') else response
    
    # 验证响应格式
    assert APIStandardizationValidator.validate_standard_response(response_dict), \
        f"标准响应格式验证失败: {response_dict}"
    
    # 验证特定字段值
    assert response_dict['success'] is True, "成功响应success字段应为True"
    assert response_dict['message'] == message, f"消息字段不匹配: 期望'{message}', 实际'{response_dict['message']}'"
    assert response_dict['data'] == data, f"数据字段不匹配: 期望{data}, 实际{response_dict['data']}"
    assert response_dict['version'] == "2.0", f"版本字段应为2.0: {response_dict['version']}"

@given(
    error=st.text(min_size=1, max_size=100),
    error_code=st.text(min_size=0, max_size=50),
    details=error_details_strategy()
)
@settings(max_examples=100, deadline=5000)
def test_error_response_format_property(error, error_code, details):
    """
    属性测试：错误响应格式一致性
    
    对于任何错误信息，错误响应应该遵循V2格式规范
    """
    # 创建错误响应
    response = error_response(error=error, error_code=error_code, details=details)
    
    # 转换为字典进行验证
    response_dict = response.dict() if hasattr(response, 'dict') else response
    
    # 验证错误响应格式
    assert APIStandardizationValidator.validate_error_response(response_dict), \
        f"错误响应格式验证失败: {response_dict}"
    
    # 验证特定字段值
    assert response_dict['success'] is False, "错误响应success字段应为False"
    assert response_dict['error'] == error, f"错误信息不匹配: 期望'{error}', 实际'{response_dict['error']}'"
    assert response_dict['error_code'] == error_code, f"错误代码不匹配: 期望'{error_code}', 实际'{response_dict['error_code']}'"
    assert response_dict['details'] == details, f"错误详情不匹配: 期望{details}, 实际{response_dict['details']}"

@given(params=pagination_params_strategy())
@settings(max_examples=50, deadline=10000)
def test_paginated_response_format_property(params):
    """
    属性测试：分页响应格式一致性
    
    对于任何分页参数，分页响应应该遵循V2格式规范
    """
    data = params['data']
    total = params['total']
    page = params['page']
    page_size = params['page_size']
    
    # 创建分页响应
    response = paginated_response(data=data, total=total, page=page, page_size=page_size)
    
    # 转换为字典进行验证
    response_dict = response.dict() if hasattr(response, 'dict') else response
    
    # 验证分页响应格式
    assert APIStandardizationValidator.validate_paginated_response(response_dict), \
        f"分页响应格式验证失败: {response_dict}"
    
    # 验证分页逻辑
    pagination = response_dict['pagination']
    total_pages = max(1, (total + page_size - 1) // page_size)
    
    assert pagination['total'] == total, f"总数不匹配: 期望{total}, 实际{pagination['total']}"
    assert pagination['page'] == page, f"页码不匹配: 期望{page}, 实际{pagination['page']}"
    assert pagination['page_size'] == page_size, f"页大小不匹配: 期望{page_size}, 实际{pagination['page_size']}"
    assert pagination['total_pages'] == total_pages, f"总页数不匹配: 期望{total_pages}, 实际{pagination['total_pages']}"
    assert pagination['has_next'] == (page < total_pages), f"has_next逻辑错误: 页{page}/{total_pages}"
    assert pagination['has_prev'] == (page > 1), f"has_prev逻辑错误: 页{page}"

@given(version=api_version_strategy())
@settings(max_examples=20, deadline=3000)
def test_api_version_validation_property(version):
    """
    属性测试：API版本验证正确性
    
    对于任何版本字符串，版本验证应该正确判断是否支持
    """
    is_supported = APIVersion.is_supported(version)
    is_deprecated = APIVersion.is_deprecated(version)
    
    # 验证版本支持逻辑
    if version in APIVersion.SUPPORTED_VERSIONS:
        assert is_supported, f"支持的版本{version}应该返回True"
    else:
        assert not is_supported, f"不支持的版本{version}应该返回False"
    
    # 验证弃用逻辑
    if version in APIVersion.DEPRECATED_VERSIONS:
        assert is_deprecated, f"弃用的版本{version}应该返回True"
        # 弃用的版本应该仍然被支持（向后兼容）
        assert is_supported, f"弃用的版本{version}应该仍然被支持"
    else:
        assert not is_deprecated, f"非弃用的版本{version}应该返回False"

@given(
    responses_data=st.lists(
        st.tuples(api_response_data_strategy(), st.text(min_size=0, max_size=50)),
        min_size=1, max_size=5
    )
)
@settings(max_examples=30, deadline=8000)
def test_response_consistency_property(responses_data):
    """
    属性测试：多响应一致性
    
    对于任何响应集合，所有响应应该具有一致的格式和版本
    """
    # 创建多个标准响应
    responses = []
    for data, message in responses_data:
        response = success_response(data=data, message=message)
        response_dict = response.dict() if hasattr(response, 'dict') else response
        responses.append(response_dict)
    
    # 验证响应一致性
    assert APIStandardizationValidator.validate_response_consistency(responses), \
        f"响应一致性验证失败: {len(responses)}个响应"
    
    # 验证所有响应都符合标准格式
    for i, response in enumerate(responses):
        assert APIStandardizationValidator.validate_standard_response(response), \
            f"第{i+1}个响应格式验证失败: {response}"

@given(
    success_count=st.integers(min_value=1, max_value=3),
    error_count=st.integers(min_value=1, max_value=3)
)
@settings(max_examples=20, deadline=8000)
def test_mixed_response_types_property(success_count, error_count):
    """
    属性测试：混合响应类型标准化
    
    对于任何成功和错误响应的组合，所有响应都应该遵循相应的标准格式
    """
    responses = []
    
    # 创建成功响应
    for i in range(success_count):
        response = success_response(data=f"data_{i}", message=f"message_{i}")
        response_dict = response.dict() if hasattr(response, 'dict') else response
        responses.append(('success', response_dict))
    
    # 创建错误响应
    for i in range(error_count):
        response = error_response(error=f"error_{i}", error_code=f"CODE_{i}")
        response_dict = response.dict() if hasattr(response, 'dict') else response
        responses.append(('error', response_dict))
    
    # 验证每个响应的格式
    for response_type, response_dict in responses:
        if response_type == 'success':
            assert APIStandardizationValidator.validate_standard_response(response_dict), \
                f"成功响应格式验证失败: {response_dict}"
            assert response_dict['success'] is True, "成功响应success字段应为True"
        else:  # error
            assert APIStandardizationValidator.validate_error_response(response_dict), \
                f"错误响应格式验证失败: {response_dict}"
            assert response_dict['success'] is False, "错误响应success字段应为False"
        
        # 验证通用字段
        assert 'version' in response_dict, "响应应包含version字段"
        assert 'timestamp' in response_dict, "响应应包含timestamp字段"
        assert response_dict['version'] == "2.0", f"版本应为2.0: {response_dict['version']}"

def run_property_tests():
    """运行所有属性测试"""
    print("🧪 开始运行API接口标准化属性测试...")
    
    test_functions = [
        ("标准响应格式一致性", test_standard_response_format_property),
        ("错误响应格式一致性", test_error_response_format_property),
        ("分页响应格式一致性", test_paginated_response_format_property),
        ("API版本验证正确性", test_api_version_validation_property),
        ("多响应一致性", test_response_consistency_property),
        ("混合响应类型标准化", test_mixed_response_types_property)
    ]
    
    results = []
    
    for test_name, test_func in test_functions:
        print(f"\n🔍 测试: {test_name}")
        try:
            # 运行属性测试
            test_func()
            print(f"✅ {test_name}: 通过")
            results.append((test_name, True, None))
        except Exception as e:
            print(f"❌ {test_name}: 失败 - {e}")
            results.append((test_name, False, str(e)))
    
    return results

def run_integration_test():
    """运行API标准化集成测试"""
    print("\n🔄 运行API标准化集成测试...")
    
    try:
        # 测试标准响应创建
        success_resp = success_response(data={"test": "data"}, message="测试成功")
        success_dict = success_resp.dict() if hasattr(success_resp, 'dict') else success_resp
        assert APIStandardizationValidator.validate_standard_response(success_dict), "标准响应验证失败"
        
        # 测试错误响应创建
        error_resp = error_response(error="测试错误", error_code="TEST_ERROR", details={"field": "value"})
        error_dict = error_resp.dict() if hasattr(error_resp, 'dict') else error_resp
        assert APIStandardizationValidator.validate_error_response(error_dict), "错误响应验证失败"
        
        # 测试分页响应创建
        test_data = [{"id": 1, "name": "item1"}, {"id": 2, "name": "item2"}]
        paginated_resp = paginated_response(data=test_data, total=10, page=1, page_size=2)
        paginated_dict = paginated_resp.dict() if hasattr(paginated_resp, 'dict') else paginated_resp
        assert APIStandardizationValidator.validate_paginated_response(paginated_dict), "分页响应验证失败"
        
        # 测试API版本管理
        assert APIVersion.is_supported("2.0"), "应该支持版本2.0"
        assert not APIVersion.is_supported("3.0"), "不应该支持版本3.0"
        assert APIVersion.is_deprecated("1.0"), "版本1.0应该被标记为弃用"
        
        # 测试响应一致性
        responses = [success_dict, error_dict, paginated_dict]
        # 注意：不同类型的响应结构不同，所以这里只测试版本一致性
        versions = set(r.get('version') for r in responses)
        assert len(versions) == 1 and '2.0' in versions, f"所有响应版本应该一致: {versions}"
        
        print("✅ 集成测试: 通过")
        return True
        
    except Exception as e:
        print(f"❌ 集成测试: 失败 - {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 API接口标准化属性测试")
    print("=" * 60)
    print("属性 25: API接口标准化")
    print("验证需求: 需求 8.4")
    print("功能: sports-systems-v2-integration, 属性 25: API接口标准化")
    print("=" * 60)
    
    # 运行属性测试
    property_results = run_property_tests()
    
    # 运行集成测试
    integration_result = run_integration_test()
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总:")
    
    passed_properties = sum(1 for _, success, _ in property_results if success)
    total_properties = len(property_results)
    
    for test_name, success, error in property_results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"   {test_name}: {status}")
        if error:
            print(f"     错误: {error}")
    
    integration_status = "✅ 通过" if integration_result else "❌ 失败"
    print(f"   集成测试: {integration_status}")
    
    total_passed = passed_properties + (1 if integration_result else 0)
    total_tests = total_properties + 1
    
    print(f"\n🎯 总体结果: {total_passed}/{total_tests} 测试通过")
    
    if total_passed == total_tests:
        print("🎉 所有属性测试通过！API接口标准化满足V2规范要求")
        return True
    else:
        print("⚠️ 部分测试失败，需要检查API接口标准化实现")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)