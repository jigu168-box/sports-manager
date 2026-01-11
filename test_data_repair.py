#!/usr/bin/env python3
"""
测试数据修复功能
验证需求 4.4, 4.5
"""

import sys
sys.path.append('backend')

from data_validator import create_data_validator, generate_quality_report, auto_fix_database
from database import get_db
from models import Student, Class, StudentClassRelation, StatusEnum
import json

def test_quality_report():
    """测试数据质量报告生成"""
    print("🧪 测试数据质量报告生成...")
    
    try:
        # 生成质量报告
        quality_report = generate_quality_report()
        
        print("✅ 数据质量报告生成成功")
        print(f"📊 质量报告摘要:")
        print(f"   总记录数: {quality_report['summary']['total_records']}")
        print(f"   总问题数: {quality_report['summary']['total_issues']}")
        print(f"   严重问题: {quality_report['summary']['critical_issues']}")
        print(f"   警告问题: {quality_report['summary']['warning_issues']}")
        print(f"   质量分数: {quality_report['summary']['quality_score']}/100")
        print(f"   健康状态: {quality_report['summary']['health_status']}")
        
        print(f"\n📋 详细信息:")
        print(f"   学生: 总数 {quality_report['details']['students']['total']}, "
              f"孤立 {quality_report['details']['students']['orphaned']}, "
              f"重复 {quality_report['details']['students']['duplicated']}")
        print(f"   班级: 总数 {quality_report['details']['classes']['total']}, "
              f"孤立 {quality_report['details']['classes']['orphaned']}")
        print(f"   关联: 总数 {quality_report['details']['relations']['total']}, "
              f"无效 {quality_report['details']['relations']['invalid']}")
        
        if quality_report['recommendations']:
            print(f"\n💡 建议:")
            for i, rec in enumerate(quality_report['recommendations'], 1):
                print(f"   {i}. {rec}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def test_auto_fix_with_test_data():
    """测试自动修复功能（使用测试数据）"""
    print("\n🧪 测试自动修复功能...")
    
    validator = create_data_validator()
    db = validator.db
    
    try:
        # 创建测试数据
        print("📝 创建测试数据...")
        
        # 1. 创建无效关联
        invalid_relation = StudentClassRelation(
            student_id=99999,  # 不存在的学生
            class_id=99999,    # 不存在的班级
            is_current=1,
            academic_year="2023-2024"
        )
        db.add(invalid_relation)
        
        # 2. 创建孤立班级
        orphaned_class = Class(
            class_code="TEST999",
            class_name="测试孤立班级",
            grade_code="99",
            grade="测试年级",
            academic_year="2023-2024"  # 添加必需的学年字段
        )
        db.add(orphaned_class)
        
        db.commit()
        print("✅ 测试数据创建完成")
        
        # 执行验证
        print("🔍 执行数据验证...")
        report = validator.validate_all()
        
        initial_issues = len(report.issues)
        print(f"发现 {initial_issues} 个问题")
        
        if initial_issues > 0:
            # 执行自动修复
            print("🔧 执行自动修复...")
            fixed_counts = validator.auto_fix_safe_issues(report)
            print(f"修复结果: {fixed_counts}")
            
            # 再次验证
            print("🔍 验证修复效果...")
            new_report = validator.validate_all()
            final_issues = len(new_report.issues)
            
            print(f"修复后问题数: {final_issues}")
            
            if final_issues < initial_issues:
                print("✅ 自动修复成功，问题数量减少")
                return True
            else:
                print("⚠️  自动修复效果不明显")
                return False
        else:
            print("ℹ️  没有发现可修复的问题")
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
        
        print("✅ 修复建议生成成功")
        
        total_suggestions = (len(suggestions['critical']) + 
                           len(suggestions['warning']) + 
                           len(suggestions['info']))
        
        print(f"📋 修复建议统计:")
        print(f"   严重问题建议: {len(suggestions['critical'])} 条")
        print(f"   警告问题建议: {len(suggestions['warning'])} 条")
        print(f"   信息问题建议: {len(suggestions['info'])} 条")
        print(f"   总建议数: {total_suggestions} 条")
        
        # 显示部分建议
        if suggestions['critical']:
            print(f"\n🚨 严重问题建议 (前3条):")
            for i, suggestion in enumerate(suggestions['critical'][:3], 1):
                print(f"   {i}. {suggestion}")
        
        if suggestions['warning']:
            print(f"\n⚠️  警告问题建议 (前3条):")
            for i, suggestion in enumerate(suggestions['warning'][:3], 1):
                print(f"   {i}. {suggestion}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("🧪 开始数据修复功能测试...")
    
    tests = [
        ("数据质量报告测试", test_quality_report),
        ("自动修复功能测试", test_auto_fix_with_test_data),
        ("修复建议功能测试", test_repair_suggestions)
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
        print("🎉 所有测试通过！数据修复功能正常")
        return True
    else:
        print("⚠️  部分测试失败，请检查问题")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)