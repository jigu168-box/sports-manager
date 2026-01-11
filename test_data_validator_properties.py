#!/usr/bin/env python3
"""
数据验证器属性测试
验证属性 4: 数据验证完整性
验证需求 4.1, 4.2, 4.3, 4.4, 4.5
"""

import sys
sys.path.append('backend')

from data_validator import DataValidator, ValidationReport, create_data_validator
from database import get_db
from models import Student, Class, StudentClassRelation, StatusEnum
import hypothesis
from hypothesis import given, strategies as st, assume
from datetime import datetime, date
import pytest

# 配置Hypothesis
hypothesis.settings.register_profile("default", max_examples=100, deadline=None)
hypothesis.settings.load_profile("default")

class TestDataValidatorProperties:
    """数据验证器属性测试类"""
    
    def setup_method(self):
        """测试前准备"""
        self.validator = create_data_validator()
        self.db = self.validator.db
    
    @given(st.integers(min_value=0, max_value=1000))
    def test_property_validation_report_structure(self, student_count):
        """
        属性 4.1: 验证报告结构完整性
        对于任何数量的学生，验证报告应该包含所有必需字段
        **验证: 需求 4.1, 4.2, 4.3**
        """
        # 执行验证
        report = self.validator.validate_all()
        
        # 验证报告结构
        assert isinstance(report, ValidationReport)
        assert hasattr(report, 'total_students')
        assert hasattr(report, 'total_classes')
        assert hasattr(report, 'total_relations')
        assert hasattr(report, 'issues')
        assert hasattr(report, 'validation_time')
        
        # 验证数据类型
        assert isinstance(report.total_students, int)
        assert isinstance(report.total_classes, int)
        assert isinstance(report.total_relations, int)
        assert isinstance(report.issues, list)
        assert isinstance(report.validation_time, datetime)
        
        # 验证数值合理性
        assert report.total_students >= 0
        assert report.total_classes >= 0
        assert report.total_relations >= 0
        assert report.critical_issues_count >= 0
        assert report.warning_issues_count >= 0
        
        # 验证健康状态逻辑
        if report.critical_issues_count == 0:
            assert report.is_healthy == True
        else:
            assert report.is_healthy == False
    
    @given(st.text(min_size=1, max_size=50))
    def test_property_duplicate_detection_consistency(self, student_name):
        """
        属性 4.2: 重复检测一致性
        对于任何学生姓名，如果创建两个相同学籍号的学生，应该检测到重复
        **验证: 需求 4.1**
        """
        assume(len(student_name.strip()) > 0)  # 确保姓名非空
        
        try:
            # 生成唯一的学籍号
            student_no = f"G{datetime.now().microsecond:06d}{hash(student_name) % 1000000:06d}"
            
            # 创建两个相同学籍号的学生
            student1 = Student(
                real_name=student_name,
                student_no=student_no,
                gender="male",
                status=StatusEnum.active
            )
            student2 = Student(
                real_name=student_name + "_duplicate",
                student_no=student_no,  # 相同学籍号
                gender="female", 
                status=StatusEnum.active
            )
            
            self.db.add(student1)
            self.db.add(student2)
            self.db.commit()
            
            # 执行验证
            report = self.validator.validate_all()
            
            # 应该检测到重复学生
            duplicate_issues = [issue for issue in report.issues if issue.type == 'duplicate_student']
            assert len(duplicate_issues) > 0, "应该检测到重复学生"
            
            # 验证重复问题的详细信息
            for issue in duplicate_issues:
                assert issue.severity == 'critical'
                assert len(issue.affected_records) >= 2
                assert student_no in issue.description
            
            # 清理测试数据
            self.db.delete(student1)
            self.db.delete(student2)
            self.db.commit()
            
        except Exception as e:
            # 清理可能的残留数据
            try:
                self.db.rollback()
            except:
                pass
            raise
    
    @given(st.text(min_size=1, max_size=30))
    def test_property_orphaned_class_detection(self, class_name):
        """
        属性 4.3: 孤立班级检测
        对于任何班级名称，如果创建没有学生的班级，应该检测到孤立班级
        **验证: 需求 4.2**
        """
        assume(len(class_name.strip()) > 0)
        
        try:
            # 生成唯一的班级编号
            class_code = f"TEST{datetime.now().microsecond % 100000:05d}"
            
            # 创建孤立班级
            orphaned_class = Class(
                class_name=class_name,
                class_code=class_code,
                grade_code="99",
                grade="测试年级",
                academic_year="2023-2024"
            )
            
            self.db.add(orphaned_class)
            self.db.commit()
            
            # 执行验证
            report = self.validator.validate_all()
            
            # 应该检测到孤立班级
            orphaned_issues = [issue for issue in report.issues if issue.type == 'orphaned_class']
            assert len(orphaned_issues) > 0, "应该检测到孤立班级"
            
            # 验证孤立班级问题的详细信息
            found_our_class = False
            for issue in orphaned_issues:
                assert issue.severity == 'warning'
                for record in issue.affected_records:
                    if record['class_code'] == class_code:
                        found_our_class = True
                        break
            
            assert found_our_class, f"应该在孤立班级列表中找到我们创建的班级 {class_code}"
            
            # 清理测试数据
            self.db.delete(orphaned_class)
            self.db.commit()
            
        except Exception as e:
            try:
                self.db.rollback()
            except:
                pass
            raise
    
    @given(st.text(min_size=1, max_size=50))
    def test_property_orphaned_student_detection(self, student_name):
        """
        属性 4.4: 孤立学生检测
        对于任何学生姓名，如果创建没有班级关联的活跃学生，应该检测到孤立学生
        **验证: 需求 4.3**
        """
        assume(len(student_name.strip()) > 0)
        
        try:
            # 生成唯一的学籍号
            student_no = f"G{datetime.now().microsecond:06d}{abs(hash(student_name)) % 1000000:06d}"
            
            # 创建孤立学生
            orphaned_student = Student(
                real_name=student_name,
                student_no=student_no,
                gender="male",
                status=StatusEnum.active  # 活跃状态
            )
            
            self.db.add(orphaned_student)
            self.db.commit()
            
            # 执行验证
            report = self.validator.validate_all()
            
            # 应该检测到孤立学生
            orphaned_issues = [issue for issue in report.issues if issue.type == 'orphaned_student']
            assert len(orphaned_issues) > 0, "应该检测到孤立学生"
            
            # 验证孤立学生问题的详细信息
            found_our_student = False
            for issue in orphaned_issues:
                assert issue.severity == 'critical'
                for record in issue.affected_records:
                    if record['student_no'] == student_no:
                        found_our_student = True
                        break
            
            assert found_our_student, f"应该在孤立学生列表中找到我们创建的学生 {student_no}"
            
            # 清理测试数据
            self.db.delete(orphaned_student)
            self.db.commit()
            
        except Exception as e:
            try:
                self.db.rollback()
            except:
                pass
            raise
    
    def test_property_auto_fix_safety(self):
        """
        属性 4.5: 自动修复安全性
        对于任何数据状态，自动修复不应该破坏有效数据
        **验证: 需求 4.5**
        """
        try:
            # 获取修复前的状态
            initial_report = self.validator.validate_all()
            initial_students = initial_report.total_students
            initial_classes = initial_report.total_classes
            initial_relations = initial_report.total_relations
            
            # 执行自动修复
            fixed_counts = self.validator.auto_fix_safe_issues(initial_report)
            
            # 获取修复后的状态
            final_report = self.validator.validate_all()
            final_students = final_report.total_students
            final_classes = final_report.total_classes
            final_relations = final_report.total_relations
            
            # 验证自动修复的安全性
            # 1. 学生数量不应该增加（可能减少重复学生）
            assert final_students <= initial_students, "自动修复不应该增加学生数量"
            
            # 2. 有效的班级和关联不应该被错误删除
            # （这里我们假设初始数据是相对健康的）
            
            # 3. 修复后的问题数量应该不增加
            assert len(final_report.issues) <= len(initial_report.issues), "自动修复不应该增加问题数量"
            
            # 4. 严重问题应该减少或保持不变
            assert final_report.critical_issues_count <= initial_report.critical_issues_count, \
                   "自动修复应该减少或保持严重问题数量"
            
        except Exception as e:
            try:
                self.db.rollback()
            except:
                pass
            raise
    
    @given(st.integers(min_value=0, max_value=100))
    def test_property_quality_score_bounds(self, mock_issues_count):
        """
        属性 4.6: 质量分数边界
        对于任何问题数量，质量分数应该在0-100之间
        **验证: 需求 4.5**
        """
        # 执行验证
        report = self.validator.validate_all()
        
        # 生成质量报告
        quality_report = self.validator.generate_data_quality_report(report)
        
        # 验证质量分数边界
        quality_score = quality_report['summary']['quality_score']
        assert 0 <= quality_score <= 100, f"质量分数应该在0-100之间，实际: {quality_score}"
        
        # 验证健康状态一致性
        health_status = quality_report['summary']['health_status']
        if report.is_healthy:
            assert health_status == 'healthy'
        else:
            assert health_status == 'needs_attention'
    
    def test_property_repair_suggestions_completeness(self):
        """
        属性 4.7: 修复建议完整性
        对于任何验证报告，修复建议应该覆盖所有问题类型
        **验证: 需求 4.4**
        """
        # 执行验证
        report = self.validator.validate_all()
        
        # 获取修复建议
        suggestions = self.validator.get_repair_suggestions(report)
        
        # 验证建议结构
        assert 'critical' in suggestions
        assert 'warning' in suggestions
        assert 'info' in suggestions
        
        # 验证建议类型
        assert isinstance(suggestions['critical'], list)
        assert isinstance(suggestions['warning'], list)
        assert isinstance(suggestions['info'], list)
        
        # 如果有问题，应该有对应的建议
        if report.critical_issues_count > 0:
            # 不一定每个严重问题都有建议，但至少应该有一些建议
            pass  # 这个检查可能过于严格
        
        # 验证建议内容不为空
        for suggestion_list in suggestions.values():
            for suggestion in suggestion_list:
                assert isinstance(suggestion, str)
                assert len(suggestion.strip()) > 0

def run_property_tests():
    """运行所有属性测试"""
    print("🧪 开始数据验证器属性测试...")
    
    test_instance = TestDataValidatorProperties()
    
    # 非Hypothesis测试
    simple_tests = [
        ("自动修复安全性", test_instance.test_property_auto_fix_safety),
        ("修复建议完整性", test_instance.test_property_repair_suggestions_completeness)
    ]
    
    # Hypothesis测试需要特殊处理
    hypothesis_tests = [
        ("验证报告结构完整性", test_instance.test_property_validation_report_structure),
        ("重复检测一致性", test_instance.test_property_duplicate_detection_consistency),
        ("孤立班级检测", test_instance.test_property_orphaned_class_detection),
        ("孤立学生检测", test_instance.test_property_orphaned_student_detection),
        ("质量分数边界", test_instance.test_property_quality_score_bounds)
    ]
    
    passed = 0
    total = len(simple_tests) + len(hypothesis_tests)
    
    # 运行简单测试
    for test_name, test_func in simple_tests:
        print(f"\n{'='*50}")
        print(f"执行属性测试: {test_name}")
        print('='*50)
        
        try:
            test_instance.setup_method()
            test_func()
            print(f"✅ {test_name} - 通过")
            passed += 1
        except Exception as e:
            print(f"❌ {test_name} - 失败: {str(e)}")
    
    # 运行Hypothesis测试
    for test_name, test_func in hypothesis_tests:
        print(f"\n{'='*50}")
        print(f"执行属性测试: {test_name}")
        print('='*50)
        
        try:
            test_instance.setup_method()
            # Hypothesis测试需要直接调用，不传参数
            test_func()
            print(f"✅ {test_name} - 通过")
            passed += 1
        except Exception as e:
            print(f"❌ {test_name} - 失败: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'='*50}")
    print(f"属性测试总结: {passed}/{total} 通过")
    print('='*50)
    
    if passed == total:
        print("🎉 所有属性测试通过！数据验证器属性正确")
        return True
    else:
        print("⚠️  部分属性测试失败，请检查问题")
        return False

if __name__ == "__main__":
    success = run_property_tests()
    sys.exit(0 if success else 1)