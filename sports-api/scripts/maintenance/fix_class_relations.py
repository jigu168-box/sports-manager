#!/usr/bin/env python3
"""
修复班级和学生-班级关联关系
根据student_class_mapping.json文件创建班级和关联关系
"""

import json
import sqlite3
from datetime import date
from pathlib import Path

# 数据库路径
# 数据库路径 (相对于项目根目录)
PROJECT_ROOT = Path(__file__).parent.parent.parent
DB_PATH = PROJECT_ROOT / "sports_teaching.db"
MAPPING_FILE = PROJECT_ROOT / "student_class_mapping.json"

# 年级编号到年级名称的映射
GRADE_CODE_TO_NAME = {
    '11': '一年级', '12': '二年级', '13': '三年级',
    '14': '四年级', '15': '五年级', '16': '六年级',
    '21': '初一', '22': '初二', '23': '初三',
    '31': '高一', '32': '高二', '33': '高三'
}

def parse_class_code(class_code):
    """解析班级编号，返回年级编号、校区编号、班级号"""
    if not class_code or len(class_code) != 5:
        return None, None, None
    grade_code = class_code[:2]
    campus_code = class_code[2:4]
    class_number = class_code[4]
    return grade_code, campus_code, class_number

def get_class_name(class_code):
    """根据班级编号生成班级名称"""
    grade_code, campus_code, class_number = parse_class_code(class_code)
    if not grade_code:
        return class_code
    
    grade_name = GRADE_CODE_TO_NAME.get(grade_code, f"年级{grade_code}")
    campus_name = {'01': '主校区', '02': '分校区', '03': '新校区'}.get(campus_code, '校区')
    return f"{campus_name}{class_number}班"

def main():
    print("=" * 60)
    print("🔧 修复班级和学生-班级关联关系")
    print("=" * 60)
    
    # 读取映射文件
    print(f"\n📖 读取映射文件: {MAPPING_FILE}")
    with open(MAPPING_FILE, 'r', encoding='utf-8') as f:
        mapping_data = json.load(f)
    
    print(f"   找到 {len(mapping_data)} 条映射记录")
    
    # 连接数据库
    print(f"\n🔌 连接数据库: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 收集所有唯一的班级编号
    class_codes = set()
    for student_id, class_info in mapping_data.items():
        class_code = class_info.get('class_name')  # 这里class_name实际上是class_code
        if class_code:
            class_codes.add(class_code)
    
    print(f"\n📊 发现 {len(class_codes)} 个唯一班级编号")
    
    # 创建班级
    print("\n🏫 创建班级...")
    created_classes = 0
    class_id_map = {}  # class_code -> class_id
    
    for class_code in sorted(class_codes):
        grade_code, campus_code, class_number = parse_class_code(class_code)
        if not grade_code:
            print(f"   ⚠️  跳过无效班级编号: {class_code}")
            continue
        
        grade_name = GRADE_CODE_TO_NAME.get(grade_code, f"年级{grade_code}")
        class_name = get_class_name(class_code)
        
        # 检查班级是否已存在
        cursor.execute("SELECT id FROM classes WHERE class_code = ?", (class_code,))
        existing = cursor.fetchone()
        
        if existing:
            class_id_map[class_code] = existing[0]
            print(f"   ℹ️  班级已存在: {class_code} ({class_name})")
        else:
            # 创建新班级
            cursor.execute("""
                INSERT INTO classes (
                    class_name, class_code, grade, grade_code, academic_year,
                    max_student_count, current_student_count, status, start_date,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            """, (
                class_name, class_code, grade_name, grade_code, '2024-2025',
                60, 0, 'active', date.today().isoformat()
            ))
            class_id_map[class_code] = cursor.lastrowid
            created_classes += 1
            print(f"   ✅ 创建班级: {class_code} ({class_name}) - ID: {cursor.lastrowid}")
    
    conn.commit()
    print(f"\n   共创建 {created_classes} 个班级")
    
    # 建立学生-班级关联
    print("\n🔗 建立学生-班级关联...")
    created_relations = 0
    skipped_relations = 0
    error_relations = 0
    
    for student_id_str, class_info in mapping_data.items():
        student_id = int(student_id_str)
        class_code = class_info.get('class_name')
        
        if not class_code or class_code not in class_id_map:
            error_relations += 1
            continue
        
        class_id = class_id_map[class_code]
        
        # 检查学生是否存在
        cursor.execute("SELECT id FROM students WHERE id = ?", (student_id,))
        if not cursor.fetchone():
            error_relations += 1
            continue
        
        # 检查关联是否已存在
        cursor.execute("""
            SELECT id FROM student_class_relations 
            WHERE student_id = ? AND class_id = ? AND is_current = 1
        """, (student_id, class_id))
        
        if cursor.fetchone():
            skipped_relations += 1
            continue
        
        # 创建关联
        cursor.execute("""
            INSERT INTO student_class_relations (
                student_id, class_id, academic_year, status, join_date, is_current, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
        """, (student_id, class_id, '2024-2025', 'active', date.today().isoformat(), 1))
        created_relations += 1
    
    conn.commit()
    
    print(f"\n   创建关联: {created_relations}")
    print(f"   跳过(已存在): {skipped_relations}")
    print(f"   错误: {error_relations}")
    
    # 更新班级学生数量
    print("\n📊 更新班级学生数量...")
    for class_code, class_id in class_id_map.items():
        cursor.execute("""
            SELECT COUNT(*) FROM student_class_relations 
            WHERE class_id = ? AND is_current = 1
        """, (class_id,))
        count = cursor.fetchone()[0]
        
        cursor.execute("""
            UPDATE classes SET current_student_count = ? WHERE id = ?
        """, (count, class_id))
    
    conn.commit()
    
    # 验证结果
    print("\n✅ 验证结果...")
    cursor.execute("SELECT COUNT(*) FROM classes")
    total_classes = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM student_class_relations WHERE is_current = 1")
    total_relations = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]
    
    print(f"   班级总数: {total_classes}")
    print(f"   学生总数: {total_students}")
    print(f"   有效关联数: {total_relations}")
    
    # 显示班级分布
    print("\n📈 班级分布:")
    cursor.execute("""
        SELECT c.grade_code, c.grade, COUNT(scr.id) as student_count
        FROM classes c
        LEFT JOIN student_class_relations scr ON c.id = scr.class_id AND scr.is_current = 1
        GROUP BY c.grade_code, c.grade
        ORDER BY c.grade_code
    """)
    for row in cursor.fetchall():
        print(f"   {row[0]} ({row[1]}): {row[2]} 人")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("🎉 修复完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
