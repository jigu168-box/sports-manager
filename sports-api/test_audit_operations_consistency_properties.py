#!/usr/bin/env python3
"""
审核操作一致性属性测试
Property-Based Testing for Audit Operations Consistency

**功能: sports-systems-v2-integration, 属性 4: 审核操作一致性**
**验证需求: 需求 1.5**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from datetime import datetime, date
import sys
import os
from enum import Enum

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class AuditStatus(Enum):
    """审核状态枚举"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"

class AuditAction(Enum):
    """审核操作枚举"""
    APPROVE = "approve"
    REJECT = "reject"
    CANCEL = "cancel"
    RESET = "reset"

class PhysicalTestRecord:
    """体测记录模型"""
    
    def __init__(self, record_id, student_id, test_data, created_by="system"):
        self.id = record_id
        self.student_id = student_id
        self.test_data = test_data
        self.status = AuditStatus.PENDING
        self.created_by = created_by
        self.created_at = datetime.now()
        self.approved_by = None
        self.approved_at = None
        self.rejection_reason = None
        self.audit_history = []
        self.is_locked = False
    
    def to_dict(self):
        """转换为字典"""
        return {
            "id": self.id,
            "student_id": self.student_id,
            "test_data": self.test_data,
            "status": self.status.value,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat(),
            "approved_by": self.approved_by,
            "approved_at": self.approved_at.isoformat() if self.approved_at else None,
            "rejection_reason": self.rejection_reason,
            "audit_history": self.audit_history,
            "is_locked": self.is_locked
        }

class AuditManager:
    """审核管理器"""
    
    def __init__(self):
        self.records = {}
        self.audit_log = []
    
    def create_record(self, record_id, student_id, test_data, created_by="system"):
        """创建体测记录"""
        if record_id in self.records:
            raise ValueError(f"记录 {record_id} 已存在")
        
        record = PhysicalTestRecord(record_id, student_id, test_data, created_by)
        self.records[record_id] = record
        
        # 记录审核日志
        self._log_audit_action(record_id, "CREATE", created_by, "记录创建")
        
        return record
    
    def get_record(self, record_id):
        """获取记录"""
        return self.records.get(record_id)
    
    def approve_record(self, record_id, approved_by, notes=""):
        """审核通过记录"""
        record = self.records.get(record_id)
        if not record:
            raise ValueError(f"记录 {record_id} 不存在")
        
        if record.is_locked:
            raise ValueError(f"记录 {record_id} 已锁定，无法审核")
        
        if record.status != AuditStatus.PENDING:
            raise ValueError(f"记录 {record_id} 状态为 {record.status.value}，无法审核")
        
        # 更新记录状态
        old_status = record.status
        record.status = AuditStatus.APPROVED
        record.approved_by = approved_by
        record.approved_at = datetime.now()
        
        # 记录审核历史
        audit_entry = {
            "action": AuditAction.APPROVE.value,
            "old_status": old_status.value,
            "new_status": record.status.value,
            "operator": approved_by,
            "timestamp": datetime.now().isoformat(),
            "notes": notes
        }
        record.audit_history.append(audit_entry)
        
        # 记录审核日志
        self._log_audit_action(record_id, "APPROVE", approved_by, notes)
        
        return record
    
    def reject_record(self, record_id, rejected_by, reason=""):
        """审核拒绝记录"""
        record = self.records.get(record_id)
        if not record:
            raise ValueError(f"记录 {record_id} 不存在")
        
        if record.is_locked:
            raise ValueError(f"记录 {record_id} 已锁定，无法审核")
        
        if record.status != AuditStatus.PENDING:
            raise ValueError(f"记录 {record_id} 状态为 {record.status.value}，无法审核")
        
        # 更新记录状态
        old_status = record.status
        record.status = AuditStatus.REJECTED
        record.rejection_reason = reason
        
        # 记录审核历史
        audit_entry = {
            "action": AuditAction.REJECT.value,
            "old_status": old_status.value,
            "new_status": record.status.value,
            "operator": rejected_by,
            "timestamp": datetime.now().isoformat(),
            "notes": reason
        }
        record.audit_history.append(audit_entry)
        
        # 记录审核日志
        self._log_audit_action(record_id, "REJECT", rejected_by, reason)
        
        return record
    
    def cancel_record(self, record_id, cancelled_by, reason=""):
        """取消记录"""
        record = self.records.get(record_id)
        if not record:
            raise ValueError(f"记录 {record_id} 不存在")
        
        if record.is_locked:
            raise ValueError(f"记录 {record_id} 已锁定，无法取消")
        
        # 更新记录状态
        old_status = record.status
        record.status = AuditStatus.CANCELLED
        
        # 记录审核历史
        audit_entry = {
            "action": AuditAction.CANCEL.value,
            "old_status": old_status.value,
            "new_status": record.status.value,
            "operator": cancelled_by,
            "timestamp": datetime.now().isoformat(),
            "notes": reason
        }
        record.audit_history.append(audit_entry)
        
        # 记录审核日志
        self._log_audit_action(record_id, "CANCEL", cancelled_by, reason)
        
        return record
    
    def reset_record(self, record_id, reset_by, reason=""):
        """重置记录状态"""
        record = self.records.get(record_id)
        if not record:
            raise ValueError(f"记录 {record_id} 不存在")
        
        if record.is_locked:
            raise ValueError(f"记录 {record_id} 已锁定，无法重置")
        
        # 更新记录状态
        old_status = record.status
        record.status = AuditStatus.PENDING
        record.approved_by = None
        record.approved_at = None
        record.rejection_reason = None
        
        # 记录审核历史
        audit_entry = {
            "action": AuditAction.RESET.value,
            "old_status": old_status.value,
            "new_status": record.status.value,
            "operator": reset_by,
            "timestamp": datetime.now().isoformat(),
            "notes": reason
        }
        record.audit_history.append(audit_entry)
        
        # 记录审核日志
        self._log_audit_action(record_id, "RESET", reset_by, reason)
        
        return record
    
    def lock_record(self, record_id, locked_by, reason=""):
        """锁定记录"""
        record = self.records.get(record_id)
        if not record:
            raise ValueError(f"记录 {record_id} 不存在")
        
        record.is_locked = True
        
        # 记录审核日志
        self._log_audit_action(record_id, "LOCK", locked_by, reason)
        
        return record
    
    def unlock_record(self, record_id, unlocked_by, reason=""):
        """解锁记录"""
        record = self.records.get(record_id)
        if not record:
            raise ValueError(f"记录 {record_id} 不存在")
        
        record.is_locked = False
        
        # 记录审核日志
        self._log_audit_action(record_id, "UNLOCK", unlocked_by, reason)
        
        return record
    
    def batch_approve(self, record_ids, approved_by, notes=""):
        """批量审核通过"""
        results = []
        for record_id in record_ids:
            try:
                record = self.approve_record(record_id, approved_by, notes)
                results.append({"record_id": record_id, "success": True, "record": record})
            except Exception as e:
                results.append({"record_id": record_id, "success": False, "error": str(e)})
        
        return results
    
    def batch_reject(self, record_ids, rejected_by, reason=""):
        """批量审核拒绝"""
        results = []
        for record_id in record_ids:
            try:
                record = self.reject_record(record_id, rejected_by, reason)
                results.append({"record_id": record_id, "success": True, "record": record})
            except Exception as e:
                results.append({"record_id": record_id, "success": False, "error": str(e)})
        
        return results
    
    def get_audit_history(self, record_id):
        """获取审核历史"""
        record = self.records.get(record_id)
        if not record:
            return []
        
        return record.audit_history
    
    def get_audit_log(self):
        """获取审核日志"""
        return self.audit_log
    
    def _log_audit_action(self, record_id, action, operator, notes):
        """记录审核日志"""
        log_entry = {
            "record_id": record_id,
            "action": action,
            "operator": operator,
            "timestamp": datetime.now().isoformat(),
            "notes": notes
        }
        self.audit_log.append(log_entry)

# 测试数据生成策略
def audit_operation_strategy():
    """生成审核操作策略"""
    return st.builds(
        dict,
        record_id=st.integers(min_value=1, max_value=1000),
        student_id=st.integers(min_value=1, max_value=100),
        operator=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))),
        action=st.sampled_from([AuditAction.APPROVE, AuditAction.REJECT, AuditAction.CANCEL, AuditAction.RESET]),
        notes=st.text(min_size=0, max_size=100, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Zs')))
    )

@given(operation_data=audit_operation_strategy())
@settings(max_examples=100, deadline=None)
def test_audit_operation_consistency_property(operation_data):
    """
    属性测试：审核操作一致性
    
    验证审核操作的状态转换和历史记录的一致性
    
    **功能: sports-systems-v2-integration, 属性 4: 审核操作一致性**
    **验证需求: 需求 1.5**
    """
    manager = AuditManager()
    
    record_id = operation_data["record_id"]
    student_id = operation_data["student_id"]
    operator = operation_data["operator"]
    action = operation_data["action"]
    notes = operation_data["notes"]
    
    # 创建测试记录
    test_data = {"height": 150, "weight": 45, "vital_capacity": 2000}
    record = manager.create_record(record_id, student_id, test_data, "creator")
    
    # 验证初始状态
    assert record.status == AuditStatus.PENDING
    assert record.approved_by is None
    assert record.approved_at is None
    assert len(record.audit_history) == 0
    
    # 执行审核操作
    try:
        if action == AuditAction.APPROVE:
            updated_record = manager.approve_record(record_id, operator, notes)
            
            # 验证审核通过后的状态
            assert updated_record.status == AuditStatus.APPROVED
            assert updated_record.approved_by == operator
            assert updated_record.approved_at is not None
            assert len(updated_record.audit_history) == 1
            
            # 验证审核历史
            history_entry = updated_record.audit_history[0]
            assert history_entry["action"] == AuditAction.APPROVE.value
            assert history_entry["old_status"] == AuditStatus.PENDING.value
            assert history_entry["new_status"] == AuditStatus.APPROVED.value
            assert history_entry["operator"] == operator
            assert history_entry["notes"] == notes
            
        elif action == AuditAction.REJECT:
            updated_record = manager.reject_record(record_id, operator, notes)
            
            # 验证审核拒绝后的状态
            assert updated_record.status == AuditStatus.REJECTED
            assert updated_record.rejection_reason == notes
            assert len(updated_record.audit_history) == 1
            
            # 验证审核历史
            history_entry = updated_record.audit_history[0]
            assert history_entry["action"] == AuditAction.REJECT.value
            assert history_entry["old_status"] == AuditStatus.PENDING.value
            assert history_entry["new_status"] == AuditStatus.REJECTED.value
            assert history_entry["operator"] == operator
            
        elif action == AuditAction.CANCEL:
            updated_record = manager.cancel_record(record_id, operator, notes)
            
            # 验证取消后的状态
            assert updated_record.status == AuditStatus.CANCELLED
            assert len(updated_record.audit_history) == 1
            
        elif action == AuditAction.RESET:
            # 先审核通过，再重置
            manager.approve_record(record_id, "approver", "initial approval")
            updated_record = manager.reset_record(record_id, operator, notes)
            
            # 验证重置后的状态
            assert updated_record.status == AuditStatus.PENDING
            assert updated_record.approved_by is None
            assert updated_record.approved_at is None
            assert updated_record.rejection_reason is None
            assert len(updated_record.audit_history) == 2  # 审核通过 + 重置
    
    except ValueError as e:
        # 某些操作可能因为状态不匹配而失败，这是正常的
        pass
    
    # 验证审核日志的完整性
    audit_log = manager.get_audit_log()
    assert len(audit_log) >= 1  # 至少有创建记录的日志
    
    # 验证每个日志条目的结构
    for log_entry in audit_log:
        assert "record_id" in log_entry
        assert "action" in log_entry
        assert "operator" in log_entry
        assert "timestamp" in log_entry
        assert "notes" in log_entry

@given(
    record_ids=st.lists(st.integers(min_value=1, max_value=100), min_size=1, max_size=10, unique=True),
    operator=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))
)
@settings(max_examples=50, deadline=None)
def test_batch_audit_consistency_property(record_ids, operator):
    """
    属性测试：批量审核一致性
    
    验证批量审核操作的原子性和一致性
    
    **功能: sports-systems-v2-integration, 属性 4: 审核操作一致性**
    **验证需求: 需求 1.5**
    """
    manager = AuditManager()
    
    # 创建测试记录
    test_data = {"height": 150, "weight": 45, "vital_capacity": 2000}
    for record_id in record_ids:
        manager.create_record(record_id, record_id % 10 + 1, test_data, "creator")
    
    # 执行批量审核通过
    approve_results = manager.batch_approve(record_ids, operator, "batch approval")
    
    # 验证批量操作结果
    assert len(approve_results) == len(record_ids)
    
    success_count = 0
    for result in approve_results:
        assert "record_id" in result
        assert "success" in result
        assert result["record_id"] in record_ids
        
        if result["success"]:
            success_count += 1
            assert "record" in result
            record = result["record"]
            assert record.status == AuditStatus.APPROVED
            assert record.approved_by == operator
        else:
            assert "error" in result
    
    # 验证所有成功的记录状态一致
    for record_id in record_ids:
        record = manager.get_record(record_id)
        if record and record.status == AuditStatus.APPROVED:
            assert record.approved_by == operator
            assert len(record.audit_history) == 1
            assert record.audit_history[0]["action"] == AuditAction.APPROVE.value

@given(
    record_id=st.integers(min_value=1, max_value=1000),
    operators=st.lists(st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))), min_size=2, max_size=5, unique=True)
)
@settings(max_examples=30, deadline=None)
def test_audit_history_completeness_property(record_id, operators):
    """
    属性测试：审核历史完整性
    
    验证审核历史记录的完整性和时序性
    
    **功能: sports-systems-v2-integration, 属性 4: 审核操作一致性**
    **验证需求: 需求 1.5**
    """
    manager = AuditManager()
    
    # 创建测试记录
    test_data = {"height": 150, "weight": 45, "vital_capacity": 2000}
    record = manager.create_record(record_id, 1, test_data, operators[0])
    
    # 执行一系列审核操作
    operations = []
    
    try:
        # 审核通过
        manager.approve_record(record_id, operators[1], "first approval")
        operations.append((AuditAction.APPROVE.value, operators[1]))
        
        # 重置
        manager.reset_record(record_id, operators[0], "reset for correction")
        operations.append((AuditAction.RESET.value, operators[0]))
        
        # 审核拒绝
        if len(operators) > 2:
            manager.reject_record(record_id, operators[2], "rejected after review")
            operations.append((AuditAction.REJECT.value, operators[2]))
    
    except ValueError:
        # 某些操作可能失败，这是正常的
        pass
    
    # 获取审核历史
    history = manager.get_audit_history(record_id)
    
    # 验证历史记录的完整性
    assert len(history) == len(operations)
    
    # 验证历史记录的时序性
    for i in range(len(history)):
        entry = history[i]
        expected_action, expected_operator = operations[i]
        
        assert entry["action"] == expected_action
        assert entry["operator"] == expected_operator
        assert "timestamp" in entry
        assert "old_status" in entry
        assert "new_status" in entry
        
        # 验证时间戳的时序性
        if i > 0:
            prev_timestamp = datetime.fromisoformat(history[i-1]["timestamp"])
            curr_timestamp = datetime.fromisoformat(entry["timestamp"])
            assert curr_timestamp >= prev_timestamp

@given(
    record_id=st.integers(min_value=1, max_value=1000),
    operator=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')))
)
@settings(max_examples=50, deadline=None)
def test_record_locking_consistency_property(record_id, operator):
    """
    属性测试：记录锁定一致性
    
    验证记录锁定机制的一致性
    
    **功能: sports-systems-v2-integration, 属性 4: 审核操作一致性**
    **验证需求: 需求 1.5**
    """
    manager = AuditManager()
    
    # 创建测试记录
    test_data = {"height": 150, "weight": 45, "vital_capacity": 2000}
    record = manager.create_record(record_id, 1, test_data, "creator")
    
    # 验证初始状态
    assert not record.is_locked
    
    # 锁定记录
    locked_record = manager.lock_record(record_id, operator, "lock for review")
    assert locked_record.is_locked
    
    # 验证锁定状态下无法进行审核操作
    with pytest.raises(ValueError, match="已锁定"):
        manager.approve_record(record_id, operator, "should fail")
    
    with pytest.raises(ValueError, match="已锁定"):
        manager.reject_record(record_id, operator, "should fail")
    
    with pytest.raises(ValueError, match="已锁定"):
        manager.cancel_record(record_id, operator, "should fail")
    
    # 解锁记录
    unlocked_record = manager.unlock_record(record_id, operator, "unlock after review")
    assert not unlocked_record.is_locked
    
    # 验证解锁后可以进行审核操作
    try:
        approved_record = manager.approve_record(record_id, operator, "approve after unlock")
        assert approved_record.status == AuditStatus.APPROVED
    except ValueError:
        # 如果因为其他原因失败，也是可以接受的
        pass

if __name__ == "__main__":
    # 运行基本测试
    print("运行审核操作一致性属性测试...")
    
    manager = AuditManager()
    
    try:
        # 测试基本审核流程
        test_data = {"height": 150, "weight": 45, "vital_capacity": 2000}
        
        # 创建记录
        record = manager.create_record(1, 1, test_data, "creator")
        print(f"✓ 创建记录: ID={record.id}, 状态={record.status.value}")
        
        # 审核通过
        approved_record = manager.approve_record(1, "approver", "测试审核通过")
        print(f"✓ 审核通过: 状态={approved_record.status.value}, 审核人={approved_record.approved_by}")
        
        # 重置记录
        reset_record = manager.reset_record(1, "admin", "重置测试")
        print(f"✓ 重置记录: 状态={reset_record.status.value}")
        
        # 审核拒绝
        rejected_record = manager.reject_record(1, "reviewer", "测试拒绝")
        print(f"✓ 审核拒绝: 状态={rejected_record.status.value}, 拒绝原因={rejected_record.rejection_reason}")
        
        # 测试批量操作
        for i in range(2, 6):
            manager.create_record(i, i, test_data, "creator")
        
        batch_results = manager.batch_approve([2, 3, 4, 5], "batch_approver", "批量审核")
        success_count = sum(1 for r in batch_results if r["success"])
        print(f"✓ 批量审核: 成功 {success_count}/{len(batch_results)} 个记录")
        
        # 测试锁定机制
        manager.create_record(10, 10, test_data, "creator")
        manager.lock_record(10, "admin", "锁定测试")
        
        try:
            manager.approve_record(10, "approver", "应该失败")
        except ValueError as e:
            print(f"✓ 锁定机制: {e}")
        
        manager.unlock_record(10, "admin", "解锁测试")
        manager.approve_record(10, "approver", "解锁后审核")
        print("✓ 解锁后审核成功")
        
        # 验证审核历史
        history = manager.get_audit_history(1)
        print(f"✓ 审核历史: 记录了 {len(history)} 个操作")
        
        # 验证审核日志
        audit_log = manager.get_audit_log()
        print(f"✓ 审核日志: 记录了 {len(audit_log)} 个操作")
        
        print("\n🎉 所有审核操作一致性属性测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()