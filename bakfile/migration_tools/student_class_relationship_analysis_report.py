#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生班级关联问题分析报告
基于对系统的深入分析，解释为什么816名学生没有年级和班级信息，以及24个班级是如何创建的
"""

import sqlite3
import json
from datetime import datetime

def generate_comprehensive_analysis():
    """生成综合分析报告"""
    
    print("📋 学生班级关联问题综合分析报告")
    print("=" * 80)
    
    print("\n🔍 问题现状:")
    print("1. 导入了816名学生，但没有年级和班级信息")
    print("2. 系统中存在24个V1编码格式的班级")
    print("3. 795名学生已通过智能算法分配到班级，21名未分配")
    
    print("\n📊 数据结构分析:")
    print("1. 学生表(students):")
    print("   - 包含816名学生的基本信息")
    print("   - 学籍号格式: G+18位身份证号")
    print("   - ❌ 没有直接的grade、class_name、class_id字段")
    print("   - ❌ 没有班级编号字段")
    
    print("\n2. 班级表(classes):")
    print("   - 包含24个班级，全部为V1编码格式")
    print("   - 班级编号格式: XXYXZ (如11011)")
    print("   - 涵盖小学1-6年级，每年级4个班")
    print("   - 创建时间: 2026-01-13 02:58:09")
    
    print("\n3. 学生-班级关联表(student_class_relations):")
    print("   - 包含795条关联记录")
    print("   - 创建时间: 2026-01-13 (与班级创建同一天)")
    print("   - 21名学生未分配班级")
    
    print("\n🔍 根本原因分析:")
    print("1. 原始导入数据问题:")
    print("   ❌ 学生数据中没有包含班级编号字段")
    print("   ❌ 学籍号(G+身份证号)不包含班级信息")
    print("   ❌ 导入时没有提供班级编号映射")
    
    print("\n2. V1编码体系理解偏差:")
    print("   ❌ 用户指出的'优先从映射字段直接获取'没有实现")
    print("   ❌ 用户指出的'从班级编号中提取'没有原始班级编号")
    print("   ❌ 混淆了学籍号和班级编号的职责")
    
    print("\n3. 智能分配算法的局限:")
    print("   ✅ 成功基于年龄创建了24个V1编码班级")
    print("   ✅ 成功分配了795名学生")
    print("   ❌ 但这不是用户期望的'从原始数据中提取'")
    print("   ❌ 这是后期补救措施，不是正确的导入流程")
    
    print("\n📋 24个班级的创建过程:")
    print("1. 智能分配算法分析了816名学生的年龄分布")
    print("2. 根据年龄映射到对应年级:")
    print("   - 6-7岁 -> 一年级 (200人)")
    print("   - 8岁 -> 二年级 (139人)")
    print("   - 9岁 -> 三年级 (170人)")
    print("   - 10岁 -> 四年级 (87人)")
    print("   - 11岁 -> 五年级 (161人)")
    print("   - 12岁 -> 六年级 (38人)")
    print("3. 为每个年级创建4个V1编码班级 (11011-11014, 12011-12014, ...)")
    print("4. 使用轮询算法将学生均匀分配到各班级")
    
    print("\n🎯 正确的解决方案:")
    print("1. 检查原始导入数据源:")
    print("   📋 Excel文件中是否包含班级编号列")
    print("   📋 是否有单独的班级编号字段")
    print("   📋 是否有年级-班级映射信息")
    
    print("\n2. 实现V1编码体系的正确导入:")
    print("   ✅ 优先从映射字段直接获取班级编号")
    print("   ✅ 其次从班级编号中提取班级信息")
    print("   ✅ 学籍号只负责个人信息提取")
    
    print("\n3. 修正导入流程:")
    print("   📝 修改导入服务，支持班级编号字段识别")
    print("   📝 实现字段映射配置")
    print("   📝 添加班级编号验证和解析")
    
    print("\n💡 立即行动建议:")
    print("1. 检查原始Excel文件，查找班级编号列")
    print("2. 如果有班级编号，重新导入并正确映射")
    print("3. 如果没有班级编号，需要用户提供班级分配规则")
    print("4. 当前的智能分配结果可以作为临时方案")
    
    # 生成详细的数据分析
    try:
        conn = sqlite3.connect('sports_teaching.db')
        cursor = conn.cursor()
        
        # 分析学生年龄分布
        cursor.execute("""
            SELECT 
                CAST((julianday('now') - julianday(birth_date)) / 365.25 AS INTEGER) as age,
                COUNT(*) as count
            FROM students 
            WHERE birth_date IS NOT NULL
            GROUP BY age
            ORDER BY age
        """)
        age_distribution = cursor.fetchall()
        
        # 分析班级分布
        cursor.execute("""
            SELECT 
                c.grade, c.class_code, c.class_name,
                COUNT(scr.student_id) as student_count
            FROM classes c
            LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
            GROUP BY c.id, c.grade, c.class_code, c.class_name
            ORDER BY c.grade_code, c.class_code
        """)
        class_distribution = cursor.fetchall()
        
        # 生成报告数据
        report_data = {
            "analysis_time": datetime.now().isoformat(),
            "problem_summary": {
                "total_students": 816,
                "assigned_students": 795,
                "unassigned_students": 21,
                "total_classes": 24,
                "all_classes_v1_format": True
            },
            "age_distribution": dict(age_distribution),
            "class_distribution": [
                {
                    "grade": grade,
                    "class_code": class_code,
                    "class_name": class_name,
                    "student_count": student_count
                }
                for grade, class_code, class_name, student_count in class_distribution
            ],
            "root_causes": [
                "原始导入数据缺少班级编号字段",
                "学籍号不包含班级信息",
                "V1编码体系的映射字段未实现",
                "导入流程没有班级编号解析"
            ],
            "solutions": [
                "检查原始Excel文件的班级编号列",
                "实现字段映射配置",
                "修正导入服务的班级编号处理",
                "添加V1编码解析和验证"
            ]
        }
        
        with open('student_class_analysis_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        conn.close()
        
        print(f"\n📄 详细分析报告已保存到: student_class_analysis_report.json")
        
    except Exception as e:
        print(f"❌ 生成报告失败: {str(e)}")

def check_original_import_files():
    """检查原始导入文件"""
    
    print("\n🔍 检查原始导入文件:")
    print("=" * 60)
    
    import os
    import glob
    
    # 查找可能的Excel文件
    excel_patterns = [
        "*.xlsx", "*.xls", "*.csv",
        "导入/*.xlsx", "导入/*.xls", "导入/*.csv",
        "exports/*.xlsx", "exports/*.xls", "exports/*.csv",
        "uploads/*.xlsx", "uploads/*.xls", "uploads/*.csv"
    ]
    
    found_files = []
    for pattern in excel_patterns:
        files = glob.glob(pattern)
        found_files.extend(files)
    
    if found_files:
        print("📋 发现可能的导入文件:")
        for file in found_files:
            file_size = os.path.getsize(file) if os.path.exists(file) else 0
            file_time = datetime.fromtimestamp(os.path.getmtime(file)).strftime("%Y-%m-%d %H:%M:%S") if os.path.exists(file) else "未知"
            print(f"   📄 {file} ({file_size} bytes, {file_time})")
    else:
        print("❌ 未发现Excel或CSV文件")
    
    # 检查导入导出目录
    import_dirs = ["导入导出", "exports", "uploads", "imports"]
    for dir_name in import_dirs:
        if os.path.exists(dir_name):
            files = os.listdir(dir_name)
            if files:
                print(f"\n📁 {dir_name} 目录内容:")
                for file in files[:10]:  # 只显示前10个
                    print(f"   📄 {file}")
                if len(files) > 10:
                    print(f"   ... 还有 {len(files) - 10} 个文件")

if __name__ == "__main__":
    generate_comprehensive_analysis()
    check_original_import_files()