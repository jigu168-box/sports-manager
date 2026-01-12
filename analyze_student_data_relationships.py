#!/usr/bin/env python3
"""
学生数据关联性和唯一性全面分析
分析学生数据在各个模块之间的关联关系和唯一性约束
"""

import sqlite3
import json
import pandas as pd
from datetime import datetime
from collections import defaultdict
import os

def analyze_student_data_relationships():
    """分析学生数据关联性和唯一性"""
    print("🔍 开始学生数据关联性和唯一性全面分析...")
    
    # 连接数据库
    db_files = [
        'sports_teaching.db',
        'backend/sports_teaching.db',
        'database/sports_teaching.db'
    ]
    
    db_path = None
    for db_file in db_files:
        if os.path.exists(db_file):
            db_path = db_file
            break
    
    if not db_path:
        print("❌ 未找到数据库文件")
        return None
    
    print(f"📂 使用数据库: {db_path}")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 分析结果
        analysis_results = {
            "database_info": {
                "path": db_path,
                "analysis_time": datetime.now().isoformat()
            },
            "table_analysis": {},
            "student_data_distribution": {},
            "relationship_analysis": {},
            "uniqueness_issues": {},
            "data_integrity_issues": {},
            "recommendations": []
        }
        
        # 1. 获取所有表信息
        print("\n1️⃣ 分析数据库表结构...")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        student_related_tables = []
        for table in tables:
            # 检查表结构
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]
            
            # 判断是否与学生相关
            student_related_fields = ['student_id', 'student_no', 'name', 'class_id', 'user_id']
            is_student_related = any(field in column_names for field in student_related_fields)
            
            if is_student_related:
                student_related_tables.append(table)
                analysis_results["table_analysis"][table] = {
                    "columns": column_names,
                    "student_fields": [field for field in student_related_fields if field in column_names]
                }
        
        print(f"✅ 发现 {len(student_related_tables)} 个学生相关表: {student_related_tables}")
        
        # 2. 分析学生数据分布
        print("\n2️⃣ 分析学生数据分布...")
        
        for table in student_related_tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                total_count = cursor.fetchone()[0]
                
                # 获取学生相关字段的统计
                table_info = analysis_results["table_analysis"][table]
                student_fields = table_info["student_fields"]
                
                field_stats = {}
                for field in student_fields:
                    try:
                        # 统计非空值
                        cursor.execute(f"SELECT COUNT(*) FROM {table} WHERE {field} IS NOT NULL AND {field} != ''")
                        non_null_count = cursor.fetchone()[0]
                        
                        # 统计唯一值
                        cursor.execute(f"SELECT COUNT(DISTINCT {field}) FROM {table} WHERE {field} IS NOT NULL AND {field} != ''")
                        unique_count = cursor.fetchone()[0]
                        
                        field_stats[field] = {
                            "non_null_count": non_null_count,
                            "unique_count": unique_count,
                            "null_count": total_count - non_null_count
                        }
                    except Exception as e:
                        field_stats[field] = {"error": str(e)}
                
                analysis_results["student_data_distribution"][table] = {
                    "total_records": total_count,
                    "field_statistics": field_stats
                }
                
                print(f"  📊 {table}: {total_count} 条记录")
                
            except Exception as e:
                print(f"  ❌ {table}: 分析失败 - {e}")
                analysis_results["student_data_distribution"][table] = {"error": str(e)}
        
        # 3. 分析关联关系
        print("\n3️⃣ 分析表间关联关系...")
        
        # 检查主要学生表
        main_student_tables = ['students', 'student', 'users']
        main_table = None
        
        for table in main_student_tables:
            if table in student_related_tables:
                main_table = table
                break
        
        if main_table:
            print(f"  📋 主学生表: {main_table}")
            
            # 获取主表的学生ID列表
            try:
                cursor.execute(f"SELECT id, student_no, name FROM {main_table} LIMIT 10")
                sample_students = cursor.fetchall()
                print(f"  📝 样本学生数据: {len(sample_students)} 条")
                
                # 分析与其他表的关联
                for other_table in student_related_tables:
                    if other_table == main_table:
                        continue
                    
                    try:
                        # 检查关联字段
                        other_fields = analysis_results["table_analysis"][other_table]["student_fields"]
                        
                        relationship_info = {
                            "related_fields": other_fields,
                            "connection_analysis": {}
                        }
                        
                        # 检查ID关联
                        if 'student_id' in other_fields:
                            cursor.execute(f"""
                                SELECT COUNT(*) FROM {other_table} o 
                                WHERE EXISTS (SELECT 1 FROM {main_table} m WHERE m.id = o.student_id)
                            """)
                            connected_count = cursor.fetchone()[0]
                            
                            cursor.execute(f"SELECT COUNT(*) FROM {other_table}")
                            total_other = cursor.fetchone()[0]
                            
                            relationship_info["connection_analysis"]["by_id"] = {
                                "connected_records": connected_count,
                                "total_records": total_other,
                                "connection_rate": f"{connected_count/total_other*100:.1f}%" if total_other > 0 else "0%"
                            }
                        
                        analysis_results["relationship_analysis"][f"{main_table}_to_{other_table}"] = relationship_info
                        
                    except Exception as e:
                        analysis_results["relationship_analysis"][f"{main_table}_to_{other_table}"] = {"error": str(e)}
            
            except Exception as e:
                print(f"  ❌ 主表分析失败: {e}")
        
        # 4. 检查唯一性问题
        print("\n4️⃣ 检查唯一性问题...")
        
        for table in student_related_tables:
            try:
                uniqueness_issues = {}
                table_info = analysis_results["table_analysis"][table]
                
                # 检查学号重复
                if 'student_no' in table_info["student_fields"]:
                    cursor.execute(f"""
                        SELECT student_no, COUNT(*) as count 
                        FROM {table} 
                        WHERE student_no IS NOT NULL AND student_no != ''
                        GROUP BY student_no 
                        HAVING COUNT(*) > 1
                        ORDER BY count DESC
                        LIMIT 10
                    """)
                    duplicates = cursor.fetchall()
                    if duplicates:
                        uniqueness_issues["student_no_duplicates"] = [
                            {"student_no": dup[0], "count": dup[1]} for dup in duplicates
                        ]
                
                # 检查姓名重复（可能正常）
                if 'name' in table_info["student_fields"]:
                    cursor.execute(f"""
                        SELECT name, COUNT(*) as count 
                        FROM {table} 
                        WHERE name IS NOT NULL AND name != ''
                        GROUP BY name 
                        HAVING COUNT(*) > 3
                        ORDER BY count DESC
                        LIMIT 5
                    """)
                    name_duplicates = cursor.fetchall()
                    if name_duplicates:
                        uniqueness_issues["name_high_duplicates"] = [
                            {"name": dup[0], "count": dup[1]} for dup in name_duplicates
                        ]
                
                if uniqueness_issues:
                    analysis_results["uniqueness_issues"][table] = uniqueness_issues
                    
            except Exception as e:
                analysis_results["uniqueness_issues"][table] = {"error": str(e)}
        
        # 5. 检查数据完整性问题
        print("\n5️⃣ 检查数据完整性问题...")
        
        integrity_issues = {}
        
        # 检查孤立记录
        for table in student_related_tables:
            if table == main_table:
                continue
                
            try:
                table_info = analysis_results["table_analysis"][table]
                if 'student_id' in table_info["student_fields"] and main_table:
                    cursor.execute(f"""
                        SELECT COUNT(*) FROM {table} o 
                        WHERE o.student_id IS NOT NULL 
                        AND NOT EXISTS (SELECT 1 FROM {main_table} m WHERE m.id = o.student_id)
                    """)
                    orphaned_count = cursor.fetchone()[0]
                    
                    if orphaned_count > 0:
                        integrity_issues[f"{table}_orphaned_records"] = {
                            "count": orphaned_count,
                            "description": f"{table}表中有{orphaned_count}条记录的student_id在主表中不存在"
                        }
                        
            except Exception as e:
                integrity_issues[f"{table}_check_error"] = {"error": str(e)}
        
        analysis_results["data_integrity_issues"] = integrity_issues
        
        # 6. 生成建议
        print("\n6️⃣ 生成优化建议...")
        
        recommendations = []
        
        # 基于分析结果生成建议
        if analysis_results["uniqueness_issues"]:
            recommendations.append({
                "priority": "HIGH",
                "category": "数据唯一性",
                "issue": "发现学号重复问题",
                "recommendation": "建立学号唯一性约束，清理重复数据",
                "action": "CREATE UNIQUE INDEX ON students(student_no)"
            })
        
        if analysis_results["data_integrity_issues"]:
            recommendations.append({
                "priority": "HIGH", 
                "category": "数据完整性",
                "issue": "发现孤立记录",
                "recommendation": "建立外键约束，清理孤立数据",
                "action": "ADD FOREIGN KEY CONSTRAINTS"
            })
        
        recommendations.append({
            "priority": "MEDIUM",
            "category": "数据标准化",
            "issue": "学生数据分散在多个表中",
            "recommendation": "建立统一的学生主表和关联表结构",
            "action": "IMPLEMENT STUDENT MASTER TABLE DESIGN"
        })
        
        recommendations.append({
            "priority": "MEDIUM",
            "category": "数据同步",
            "issue": "各模块间学生数据可能不同步",
            "recommendation": "实现学生数据变更的自动同步机制",
            "action": "IMPLEMENT DATA SYNC TRIGGERS"
        })
        
        analysis_results["recommendations"] = recommendations
        
        conn.close()
        
        return analysis_results
        
    except Exception as e:
        print(f"❌ 数据库分析失败: {e}")
        return None

def generate_detailed_report(analysis_results):
    """生成详细的分析报告"""
    if not analysis_results:
        return None
    
    print("\n📊 生成详细分析报告...")
    
    # 保存JSON报告
    report_file = f"student_data_relationship_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(analysis_results, f, indent=2, ensure_ascii=False)
    
    # 生成Markdown报告
    md_report = f"""# 学生数据关联性和唯一性分析报告

## 📋 分析概览

**分析时间**: {analysis_results['database_info']['analysis_time']}
**数据库路径**: {analysis_results['database_info']['path']}

## 🗃️ 学生相关表分析

"""
    
    # 表结构分析
    for table, info in analysis_results["table_analysis"].items():
        md_report += f"### {table}\n"
        md_report += f"- **学生相关字段**: {', '.join(info['student_fields'])}\n"
        md_report += f"- **总字段数**: {len(info['columns'])}\n\n"
    
    # 数据分布分析
    md_report += "## 📊 数据分布统计\n\n"
    for table, stats in analysis_results["student_data_distribution"].items():
        if "error" not in stats:
            md_report += f"### {table}\n"
            md_report += f"- **总记录数**: {stats['total_records']}\n"
            
            for field, field_stats in stats["field_statistics"].items():
                if "error" not in field_stats:
                    md_report += f"- **{field}**: 非空 {field_stats['non_null_count']}, 唯一值 {field_stats['unique_count']}, 空值 {field_stats['null_count']}\n"
            md_report += "\n"
    
    # 关联关系分析
    if analysis_results["relationship_analysis"]:
        md_report += "## 🔗 表间关联关系\n\n"
        for relationship, info in analysis_results["relationship_analysis"].items():
            if "error" not in info:
                md_report += f"### {relationship}\n"
                if "connection_analysis" in info and "by_id" in info["connection_analysis"]:
                    conn_info = info["connection_analysis"]["by_id"]
                    md_report += f"- **关联率**: {conn_info['connection_rate']}\n"
                    md_report += f"- **关联记录**: {conn_info['connected_records']}/{conn_info['total_records']}\n"
                md_report += "\n"
    
    # 唯一性问题
    if analysis_results["uniqueness_issues"]:
        md_report += "## ⚠️ 唯一性问题\n\n"
        for table, issues in analysis_results["uniqueness_issues"].items():
            if "error" not in issues:
                md_report += f"### {table}\n"
                if "student_no_duplicates" in issues:
                    md_report += "**学号重复问题**:\n"
                    for dup in issues["student_no_duplicates"]:
                        md_report += f"- 学号 `{dup['student_no']}` 重复 {dup['count']} 次\n"
                md_report += "\n"
    
    # 数据完整性问题
    if analysis_results["data_integrity_issues"]:
        md_report += "## 🔍 数据完整性问题\n\n"
        for issue, info in analysis_results["data_integrity_issues"].items():
            if "error" not in info:
                md_report += f"- **{issue}**: {info['description']}\n"
        md_report += "\n"
    
    # 优化建议
    md_report += "## 💡 优化建议\n\n"
    for i, rec in enumerate(analysis_results["recommendations"], 1):
        md_report += f"### {i}. {rec['category']} ({rec['priority']})\n"
        md_report += f"**问题**: {rec['issue']}\n"
        md_report += f"**建议**: {rec['recommendation']}\n"
        md_report += f"**行动**: `{rec['action']}`\n\n"
    
    # 保存Markdown报告
    md_file = f"STUDENT_DATA_RELATIONSHIP_ANALYSIS_REPORT.md"
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write(md_report)
    
    print(f"📋 JSON报告已保存: {report_file}")
    print(f"📋 Markdown报告已保存: {md_file}")
    
    return md_file

def main():
    """主函数"""
    print("🚀 开始学生数据关联性和唯一性全面分析...")
    
    # 执行分析
    results = analyze_student_data_relationships()
    
    if results:
        # 生成报告
        report_file = generate_detailed_report(results)
        
        # 显示摘要
        print("\n🎯 分析摘要:")
        print(f"   学生相关表数量: {len(results['table_analysis'])}")
        print(f"   发现唯一性问题: {len(results['uniqueness_issues'])} 个表")
        print(f"   发现完整性问题: {len(results['data_integrity_issues'])} 个")
        print(f"   生成建议数量: {len(results['recommendations'])}")
        
        # 显示关键问题
        if results["uniqueness_issues"]:
            print("\n⚠️ 关键唯一性问题:")
            for table, issues in results["uniqueness_issues"].items():
                if "student_no_duplicates" in issues:
                    print(f"   {table}: 发现学号重复")
        
        if results["data_integrity_issues"]:
            print("\n🔍 关键完整性问题:")
            for issue, info in results["data_integrity_issues"].items():
                if "error" not in info:
                    print(f"   {issue}: {info.get('count', 'N/A')} 条记录")
        
        print(f"\n📋 详细报告请查看: {report_file}")
        
    else:
        print("❌ 分析失败，请检查数据库连接")

if __name__ == "__main__":
    main()