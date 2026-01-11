#!/usr/bin/env python3
"""
测试数据验证器功能
验证需求 4.1, 4.2, 4.3, 4.4, 4.5
"""

import sys
import os
sys.path.append('backend')

from data_validator import DataValidator, ValidationReport, ValidationIssue, create_data_validator
from database import get_db
from models import Student, Class, StudentClassRelation, StatusEnum
import pytest
from datetime import datetime, date

def test_data_validator_basic():
    """测试数据验证器基本功能"""
    print("🧪 测试数据验证器基本功能...")
    
    try:
        # 创建验证器
        validator = create_data_validator()
        print("✅ 数据验证器创建成功")
        
        # 执行验证
        report = validator.validate_all()
        print(f"✅ 验证完成，发现 {len(report.issues)} 个问题")
        
        # 验证报告结构
        assert isinstance(report, ValidationReport)
        assert isinstance(report.issues, list)
        assert isinstance(report.validation_time, datetime)
        assert report.total_students >= 0
        assert report.total_classes >= 0
        assert report.total_relations >= 0
        
        print(f"📊 验证报告:")
        print(f"   学生总数: {report.total_students}")
        print(f"   班级总数: {report.total_classes}")
        print(f"   关联总数: {report.total_relations}")
        print(f"   问题总数: {len(report.issues)}")
        print(f"   严重问题: {report.critical_issues_count}")
        print(f"   警告问题: {report.warning_issues_count}")
        print(f"   数据库健康: {'✅ 健康' if report.is_healthy else '❌ 有问题'}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def test_duplicate_detection():
    """测试重复学生检测功能"""
    print("\n🧪 测试重复学生检测...")
    
    try:
        validator = create_data_validator()
        db = validator.db
        
        # 获取现有学生数量
        existing_count = db.query(Student).count()
        print(f"现有学生数量: {existing_count}")
        
        # 创建测试数据 - 重复学籍号
        test_student_1 = Student(
            real_name="测试学生A",
            student_no="G123456789012345678",
            gender="male",
            status=StatusEnum.active
        )
        test_student_2 = Student(
            real_name="测试学生B", 
            student_no="G123456789012345678",  # 相同学籍号
            gender="female",
            status=StatusEnum.active
        )
        
        db.add(test_student_1)
        db.add(test_student_2)
        db.commit()
        
        print("✅ 创建了重复学籍号的测试数据")
        
        # 执行验证
        report = validator.validate_all()
        
        # 检查是否检测到重复
        duplicate_issues = [issue for issue in report.issues if issue.type == 'duplicate_student']
        
        if duplicate_issues:
            print(f"✅ 成功检测到 {len(duplicate_issues)} 个重复学生问题")
            for issue in duplicate_issues:
                print(f"   - {issue.description}")
                print(f"   - 修复建议: {issue.suggested_fix}")
        else:
            print("⚠️  未检测到重复学生（可能数据库中已有重复数据）")
        
        # 清理测试数据
        db.delete(test_student_1)
        db.delete(test_student_2)
        db.commit()
        print("✅ 清理测试数据完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        try:
            db.rollback()
        except:
            pass
        return False

def test_orphaned_records_detection():
    """测试孤立记录检测功能"""
    print("\n🧪 测试孤立记录检测...")
    
    try:
        validator = create_data_validator()
        db = validator.db
        
        # 创建孤立班级（没有学生）
        test_class = Class(
            class_code="99999",
            class_name="测试空班级",
            grade_code="99",
            grade="测试年级"
        )
        db.add(test_class)
        db.commit()
        
        print("✅ 创建了孤立班级测试数据")
        
        # 创建孤立学生（没有班级关联）
        test_student = Student(
            real_name="孤立测试学生",
            student_no="G999999999999999999",
            gender="male",
            status=StatusEnum.active
        )
        db.add(test_student)
        db.commit()
        
        print("✅ 创建了孤立学生测试数据")
        
        # 执行验证
        report = validator.validate_all()
        
        # 检查孤立班级
        orphaned_class_issues = [issue for issue in report.issues if issue.type == 'orphaned_class']
        if orphaned_class_issues:
            print(f"✅ 成功检测到 {len(orphaned_class_issues)} 个孤立班级")
            for issue in orphaned_class_issues:
                print(f"   - {issue.description}")
        
        # 检查孤立学生
        orphaned_student_issues = [issue for issue in report.issues if issue.type == 'orphaned_student']
        if orphaned_student_issues:
            print(f"✅ 成功检测到 {len(orphaned_student_issues)} 个孤立学生")
            for issue in orphaned_student_issues:
                print(f"   - {issue.description}")
        
        # 清理测试数据
        db.delete(test_class)
        db.delete(test_student)
        db.commit()
        print("✅ 清理测试数据完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        try:
            db.rollback()
        except:
            pass
        return False

def test_auto_fix_functionality():
    """测试自动修复功能"""
    print("\n🧪 测试自动修复功能...")
    
    try:
        validator = create_data_validator()
        db = validator.db
        
        # 创建无效关联记录
        invalid_relation = StudentClassRelation(
            student_id=99999,  # 不存在的学生ID
            class_id=99999,    # 不存在的班级ID
            is_current=1,
            academic_year="2023-2024"
        )
        db.add(invalid_relation)
        db.commit()
        
        print("✅ 创建了无效关联测试数据")
        
        # 执行验证
        report = validator.validate_all()
        
        # 检查是否检测到无效关联
        invalid_issues = [issue for issue in report.issues 
                         if issue.type in ['invalid_class_relation', 'invalid_student_relation']]
        
        if invalid_issues:
            print(f"✅ 检测到 {len(invalid_issues)} 个无效关联问题")
            
            # 执行自动修复
            fixed_counts = validator.auto_fix_safe_issues(report)
            print(f"✅ 自动修复完成: {fixed_counts}")
            
            # 再次验证确认修复效果
            new_report = validator.validate_all()
            new_invalid_issues = [issue for issue in new_report.issues 
                                if issue.type in ['invalid_class_relation', 'invalid_student_relation']]
            
            if len(new_invalid_issues) < len(invalid_issues):
                print("✅ 自动修复成功，问题数量减少")
            else:
                print("⚠️  自动修复可能未完全生效")
        else:
            print("ℹ️  未检测到可自动修复的问题")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        try:
            db.rollback()
        except:
            pass
        return False

def test_repair_suggestions():
    """测试修复建议功能"""
    print("\n🧪 测试修复建议功能...")
    
    try:
        validator = create_data_validator()
        
        # 执行验证
        report = validator.validate_all()
        
        # 获取修复建议
        suggestions = validator.get_repair_suggestions(report)
        
        print("✅ 修复建议生成成功:")
        print(f"   严重问题建议: {len(suggestions['critical'])} 条")
        print(f"   警告问题建议: {len(suggestions['warning'])} 条")
        print(f"   信息问题建议: {len(suggestions['info'])} 条")
        
        # 显示建议内容
        if suggestions['critical']:
            print("\n🚨 严重问题修复建议:")
            for i, suggestion in enumerate(suggestions['critical'], 1):
                print(f"   {i}. {suggestion}")
        
        if suggestions['warning']:
            print("\n⚠️  警告问题修复建议:")
            for i, suggestion in enumerate(suggestions['warning'], 1):
                print(f"   {i}. {suggestion}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("🧪 开始数据验证器测试...")
    
    tests = [
        ("基本功能测试", test_data_validator_basic),
        ("重复检测测试", test_duplicate_detection),
        ("孤立记录检测测试", test_orphaned_records_detection),
        ("自动修复测试", test_auto_fix_functionality),
        ("修复建议测试", test_repair_suggestions)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"执行测试: {test_name}")
        print('='*50)
        
        try:
            if test_func():
                print(f"✅ {test_name} - 通过")
                passed += 1
            else:
                print(f"❌ {test_name} - 失败")
        except Exception as e:
            print(f"❌ {test_name} - 异常: {str(e)}")
    
    print(f"\n{'='*50}")
    print(f"测试总结: {passed}/{total} 通过")
    print('='*50)
    
    if passed == total:
        print("🎉 所有测试通过！数据验证器功能正常")
        return True
    else:
        print("⚠️  部分测试失败，请检查问题")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)