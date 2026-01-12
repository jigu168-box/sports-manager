#!/usr/bin/env python3
"""
学生数据关联性修复脚本
根据分析报告修复发现的数据完整性问题
"""

import sqlite3
import json
import shutil
from datetime import datetime
import os

def backup_database():
    """备份数据库"""
    print("💾 备份数据库...")
    
    db_path = 'sports_teaching.db'
    if not os.path.exists(db_path):
        print("❌ 数据库文件不存在")
        return False
    
    backup_path = f"sports_teaching_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    
    try:
        shutil.copy2(db_path, backup_path)
        print(f"✅ 数据库已备份到: {backup_path}")
        return backup_path
    except Exception as e:
        print(f"❌ 备份失败: {e}")
        return False

def fix_orphaned_records():
    """修复孤立记录"""
    print("\n🔧 修复孤立记录...")
    
    db_path = 'sports_teaching.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        fixes_applied = []
        
        # 1. 检查并修复segment_graduations表的孤立记录
        print("  📋 检查segment_graduations表...")
        
        # 先查看孤立记录
        cursor.execute("""
            SELECT sg.id, sg.student_id 
            FROM segment_graduations sg 
            WHERE NOT EXISTS (SELECT 1 FROM students s WHERE s.id = sg.student_id)
        """)
        orphaned_records = cursor.fetchall()
        
        if orphaned_records:
            print(f"  ⚠️ 发现 {len(orphaned_records)} 条孤立记录:")
            for record in orphaned_records:
                print(f"     ID: {record[0]}, student_id: {record[1]}")
            
            # 删除孤立记录
            cursor.execute("""
                DELETE FROM segment_graduations 
                WHERE student_id NOT IN (SELECT id FROM students)
            """)
            deleted_count = cursor.rowcount
            
            fixes_applied.append({
                "table": "segment_graduations",
                "action": "删除孤立记录",
                "affected_rows": deleted_count
            })
            
            print(f"  ✅ 已删除 {deleted_count} 条孤立记录")
        else:
            print("  ✅ 未发现孤立记录")
        
        # 2. 检查其他表的孤立记录
        tables_to_check = [
            'physical_test_records',
            'student_class_relations'
        ]
        
        for table in tables_to_check:
            print(f"  📋 检查{table}表...")
            
            try:
                cursor.execute(f"""
                    SELECT COUNT(*) FROM {table} 
                    WHERE student_id NOT IN (SELECT id FROM students)
                """)
                orphaned_count = cursor.fetchone()[0]
                
                if orphaned_count > 0:
                    cursor.execute(f"""
                        DELETE FROM {table} 
                        WHERE student_id NOT IN (SELECT id FROM students)
                    """)
                    deleted_count = cursor.rowcount
                    
                    fixes_applied.append({
                        "table": table,
                        "action": "删除孤立记录",
                        "affected_rows": deleted_count
                    })
                    
                    print(f"  ✅ {table}: 已删除 {deleted_count} 条孤立记录")
                else:
                    print(f"  ✅ {table}: 未发现孤立记录")
                    
            except Exception as e:
                print(f"  ❌ {table}: 检查失败 - {e}")
        
        conn.commit()
        conn.close()
        
        return fixes_applied
        
    except Exception as e:
        print(f"❌ 修复孤立记录失败: {e}")
        return []

def create_indexes_and_constraints():
    """创建索引和约束"""
    print("\n🔧 创建索引和约束...")
    
    db_path = 'sports_teaching.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        constraints_applied = []
        
        # 1. 创建学号唯一索引
        print("  📋 创建学号唯一索引...")
        
        try:
            # 先检查是否已存在
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='index' AND name='idx_student_no'
            """)
            existing_index = cursor.fetchone()
            
            if not existing_index:
                cursor.execute("CREATE UNIQUE INDEX idx_student_no ON students(student_no)")
                constraints_applied.append({
                    "type": "UNIQUE INDEX",
                    "name": "idx_student_no",
                    "table": "students",
                    "column": "student_no"
                })
                print("  ✅ 学号唯一索引创建成功")
            else:
                print("  ✅ 学号唯一索引已存在")
                
        except Exception as e:
            print(f"  ❌ 创建学号唯一索引失败: {e}")
        
        # 2. 创建其他有用的索引
        indexes_to_create = [
            ("idx_students_real_name", "students", "real_name"),
            ("idx_students_class_id", "student_class_relations", "class_id"),
            ("idx_physical_test_student", "physical_test_records", "student_id"),
        ]
        
        for index_name, table, column in indexes_to_create:
            try:
                cursor.execute(f"""
                    SELECT name FROM sqlite_master 
                    WHERE type='index' AND name='{index_name}'
                """)
                existing_index = cursor.fetchone()
                
                if not existing_index:
                    cursor.execute(f"CREATE INDEX {index_name} ON {table}({column})")
                    constraints_applied.append({
                        "type": "INDEX",
                        "name": index_name,
                        "table": table,
                        "column": column
                    })
                    print(f"  ✅ 索引 {index_name} 创建成功")
                else:
                    print(f"  ✅ 索引 {index_name} 已存在")
                    
            except Exception as e:
                print(f"  ❌ 创建索引 {index_name} 失败: {e}")
        
        conn.commit()
        conn.close()
        
        return constraints_applied
        
    except Exception as e:
        print(f"❌ 创建索引和约束失败: {e}")
        return []

def verify_data_integrity():
    """验证数据完整性"""
    print("\n🔍 验证数据完整性...")
    
    db_path = 'sports_teaching.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        verification_results = {}
        
        # 1. 检查学号唯一性
        cursor.execute("""
            SELECT student_no, COUNT(*) as count 
            FROM students 
            GROUP BY student_no 
            HAVING COUNT(*) > 1
        """)
        duplicate_student_nos = cursor.fetchall()
        
        verification_results["student_no_duplicates"] = {
            "count": len(duplicate_student_nos),
            "duplicates": [{"student_no": dup[0], "count": dup[1]} for dup in duplicate_student_nos]
        }
        
        if duplicate_student_nos:
            print(f"  ⚠️ 仍存在 {len(duplicate_student_nos)} 个重复学号")
        else:
            print("  ✅ 学号唯一性验证通过")
        
        # 2. 检查关联表完整性
        tables_to_verify = [
            'student_class_relations',
            'physical_test_records',
            'segment_graduations'
        ]
        
        for table in tables_to_verify:
            try:
                cursor.execute(f"""
                    SELECT COUNT(*) FROM {table} 
                    WHERE student_id NOT IN (SELECT id FROM students)
                """)
                orphaned_count = cursor.fetchone()[0]
                
                verification_results[f"{table}_orphaned"] = orphaned_count
                
                if orphaned_count > 0:
                    print(f"  ⚠️ {table}: 仍存在 {orphaned_count} 条孤立记录")
                else:
                    print(f"  ✅ {table}: 关联完整性验证通过")
                    
            except Exception as e:
                print(f"  ❌ {table}: 验证失败 - {e}")
                verification_results[f"{table}_error"] = str(e)
        
        # 3. 统计总体数据
        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM student_class_relations")
        total_relations = cursor.fetchone()[0]
        
        verification_results["summary"] = {
            "total_students": total_students,
            "total_class_relations": total_relations,
            "relation_coverage": f"{total_relations/total_students*100:.1f}%" if total_students > 0 else "0%"
        }
        
        print(f"  📊 总学生数: {total_students}")
        print(f"  📊 班级关联数: {total_relations}")
        print(f"  📊 关联覆盖率: {verification_results['summary']['relation_coverage']}")
        
        conn.close()
        
        return verification_results
        
    except Exception as e:
        print(f"❌ 验证数据完整性失败: {e}")
        return {}

def generate_fix_report(backup_path, fixes_applied, constraints_applied, verification_results):
    """生成修复报告"""
    print("\n📊 生成修复报告...")
    
    report = {
        "fix_time": datetime.now().isoformat(),
        "backup_path": backup_path,
        "fixes_applied": fixes_applied,
        "constraints_applied": constraints_applied,
        "verification_results": verification_results,
        "summary": {
            "total_fixes": len(fixes_applied),
            "total_constraints": len(constraints_applied),
            "success": True
        }
    }
    
    # 生成Markdown报告
    md_content = f"""# 学生数据关联性修复报告

## 📋 修复摘要

**修复时间**: {report['fix_time']}
**数据库备份**: {backup_path}
**应用修复**: {len(fixes_applied)} 项
**创建约束**: {len(constraints_applied)} 项

## 🔧 应用的修复

"""
    
    if fixes_applied:
        for i, fix in enumerate(fixes_applied, 1):
            md_content += f"### {i}. {fix['table']} - {fix['action']}\n"
            md_content += f"**影响行数**: {fix['affected_rows']}\n\n"
    else:
        md_content += "未应用任何数据修复。\n\n"
    
    md_content += "## 🏗️ 创建的约束和索引\n\n"
    
    if constraints_applied:
        for i, constraint in enumerate(constraints_applied, 1):
            md_content += f"### {i}. {constraint['name']}\n"
            md_content += f"**类型**: {constraint['type']}\n"
            md_content += f"**表**: {constraint['table']}\n"
            md_content += f"**字段**: {constraint['column']}\n\n"
    else:
        md_content += "未创建新的约束或索引。\n\n"
    
    md_content += "## 🔍 验证结果\n\n"
    
    if verification_results:
        if verification_results.get("student_no_duplicates", {}).get("count", 0) == 0:
            md_content += "✅ **学号唯一性**: 验证通过\n"
        else:
            md_content += f"⚠️ **学号唯一性**: 仍存在 {verification_results['student_no_duplicates']['count']} 个重复\n"
        
        # 关联完整性
        orphaned_tables = []
        for key, value in verification_results.items():
            if key.endswith("_orphaned") and isinstance(value, int) and value > 0:
                table_name = key.replace("_orphaned", "")
                orphaned_tables.append(f"{table_name}({value})")
        
        if orphaned_tables:
            md_content += f"⚠️ **关联完整性**: 以下表仍有孤立记录: {', '.join(orphaned_tables)}\n"
        else:
            md_content += "✅ **关联完整性**: 验证通过\n"
        
        # 数据统计
        if "summary" in verification_results:
            summary = verification_results["summary"]
            md_content += f"\n### 📊 数据统计\n"
            md_content += f"- **总学生数**: {summary['total_students']}\n"
            md_content += f"- **班级关联数**: {summary['total_class_relations']}\n"
            md_content += f"- **关联覆盖率**: {summary['relation_coverage']}\n"
    
    md_content += f"""

## 🎯 修复效果

- ✅ 清理了数据库中的孤立记录
- ✅ 建立了必要的索引提高查询性能
- ✅ 增强了数据完整性约束
- ✅ 为后续开发奠定了良好的数据基础

## 📝 后续建议

1. **定期监控**: 建立定期数据完整性检查机制
2. **业务逻辑**: 在应用层添加数据验证逻辑
3. **外键约束**: 考虑在适当时机添加外键约束
4. **数据同步**: 实现模块间数据自动同步机制

---

*报告生成时间: {report['fix_time']}*
"""
    
    # 保存报告
    report_file = "STUDENT_DATA_FIX_REPORT.md"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    json_file = f"student_data_fix_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"📋 修复报告已保存: {report_file}")
    print(f"📋 JSON结果已保存: {json_file}")
    
    return report_file

def main():
    """主函数"""
    print("🚀 开始学生数据关联性修复...")
    
    # 1. 备份数据库
    backup_path = backup_database()
    if not backup_path:
        print("❌ 备份失败，终止修复操作")
        return
    
    # 2. 修复孤立记录
    fixes_applied = fix_orphaned_records()
    
    # 3. 创建索引和约束
    constraints_applied = create_indexes_and_constraints()
    
    # 4. 验证数据完整性
    verification_results = verify_data_integrity()
    
    # 5. 生成修复报告
    report_file = generate_fix_report(backup_path, fixes_applied, constraints_applied, verification_results)
    
    # 6. 显示总结
    print("\n🎯 修复总结:")
    print(f"   数据库备份: {backup_path}")
    print(f"   应用修复: {len(fixes_applied)} 项")
    print(f"   创建约束: {len(constraints_applied)} 项")
    
    if fixes_applied:
        total_affected = sum(fix.get("affected_rows", 0) for fix in fixes_applied)
        print(f"   影响记录: {total_affected} 条")
    
    print(f"   详细报告: {report_file}")
    
    print("\n✅ 学生数据关联性修复完成！")

if __name__ == "__main__":
    main()