#!/usr/bin/env python3
"""
运行数据验证器检查当前数据库状态
"""

import sys
sys.path.append('backend')

from data_validator import validate_database

def main():
    print('🔍 开始数据库验证...')
    
    try:
        report = validate_database()
        
        print(f'\n📊 验证报告:')
        print(f'学生总数: {report.total_students}')
        print(f'班级总数: {report.total_classes}')
        print(f'关联总数: {report.total_relations}')
        print(f'问题总数: {len(report.issues)}')
        print(f'严重问题: {report.critical_issues_count}')
        print(f'警告问题: {report.warning_issues_count}')
        print(f'数据库健康: {"✅ 健康" if report.is_healthy else "❌ 有问题"}')
        
        if report.issues:
            print(f'\n🔍 问题详情:')
            for i, issue in enumerate(report.issues[:10], 1):  # 显示前10个问题
                print(f'{i}. [{issue.severity.upper()}] {issue.description}')
                print(f'   修复建议: {issue.suggested_fix}')
                if len(issue.affected_records) > 0:
                    print(f'   影响记录数: {len(issue.affected_records)}')
                print()
        
        return report.is_healthy
        
    except Exception as e:
        print(f'❌ 验证失败: {str(e)}')
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)