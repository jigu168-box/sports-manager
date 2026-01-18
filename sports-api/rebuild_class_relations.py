#!/usr/bin/env python3
"""
重建班级和学生-班级关联关系
通过学籍号从学生数据中提取年级和班级信息，自动创建班级和关联
"""

import sqlite3
from datetime import date
from pathlib import Path
from collections import defaultdict

# 数据库路径
DB_PATH = Path(__file__).parent / "sports_teaching.db"

# 年级编号到年级名称的映射
GRADE_CODE_TO_NAME = {
    '11': '一年级', '12': '二年级', '13': '三年级',
    '14': '四年级', '15': '五年级', '16': '六年级',
    '21': '初一', '22': '初二', '23': '初三',
    '31': '高一', '32': '高二', '33': '高三'
}

def parse_student_no(student_no):
    """
    从学籍号解析年级和班级信息
    学籍号格式: G + 年级编号(2位) + 校区编号(2位) + 班级号(1位) + 出生日期(8位) + 序号(4位)
    例如: G110106201906103314
    - G: 前缀
    - 11: 年级编号（一年级）
    - 01: 校区编号
    - 0: 班级号（第0班，实际是第1班，需要+1）
    - 6: 班级号的一部分？
    
    实际格式可能是: G + 身份证号前6位 + 出生日期 + 序号
    需要从其他地方获取班级信息
    """
    if not student_no or len(student_no) < 10:
        return None, None
    
    # 尝试从学籍号开头解析（如果是 G + 年级编号格式）
    if student_no.startswith('G'):
        # 检查是否是 G + 年级编号 格式
        potential_grade = student_no[1:3]
        if potential_grade in GRADE_CODE_TO_NAME:
            # 格式: G + 年级(2) + 校区(2) + 班级(1) + ...
            grade_code = potential_grade
            campus_code = student_no[3:5]
            class_number = student_no[5]
            class_code = f"{grade_code}{campus_code}{class_number}"
            return grade_code, class_code
    
    return None, None

def get_class_name(class_code, grade_code):
    """根据班级编号生成班级名称"""
    if not class_code or len(class_code) != 5:
        return None
    
    campus_code = class_code[2:4]
    class_number = class_code[4]
    
    campus_name = {'01': '主校区', '02': '分校区', '03': '新校区'}.get(campus_code, '校区')
    return f"{campus_name}{class_number}班"

def main():
    print("=" * 60)
    print("🔧 重建班级和学生-班级关联关系")
    print("=" * 60)
    
    # 连接数据库
    print(f"\n🔌 连接数据库: {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 获取所有学生
    cursor.execute("SELECT id, student_no, real_name FROM students")
    students = cursor.fetchall()
    print(f"\n📊 找到 {len(students)} 个学生")
    
    # 分析学生的班级分布
    class_students = defaultdict(list)  # class_code -> [(student_id, student_name), ...]
    no_class_students = []
    
    for student_id, student_no, real_name in students:
        grade_code, class_code = parse_student_no(student_no)
        if class_code:
            class_students[class_code].append((student_id, real_name, grade_code))
        else:
            no_class_students.append((student_id, student_no, real_name))
    
    print(f"   可解析班级的学生: {sum(len(v) for v in class_students.values())}")
    print(f"   无法解析班级的学生: {len(no_class_students)}")
    
    if no_class_students:
        print(f"\n⚠️  无法解析班级的学生示例（前5个）:")
        for sid, sno, name in no_class_students[:5]:
            print(f"     ID:{sid}, 学籍号:{sno}, 姓名:{name}")
    
    # 清空现有班级和关联（如果需要重建）
    print("\n🗑️  清空现有班级和关联...")
    cursor.execute("DELETE FROM student_class_relations")
    cursor.execute("DELETE FROM classes")
    conn.commit()
    
    # 创建班级
    print("\n🏫 创建班级...")
    class_id_map = {}  # class_code -> class_id
    
    for class_code in sorted(class_students.keys()):
        students_in_class = class_students[class_code]
        if not students_in_class:
            continue
        
        grade_code = students_in_class[0][2]  # 从第一个学生获取年级
        grade_name = GRADE_CODE_TO_NAME.get(grade_code, f"年级{grade_code}")
        class_name = get_class_name(class_code, grade_code)
        
        if not class_name:
            print(f"   ⚠️  跳过无效班级编号: {class_code}")
            continue
        
        # 创建班级
        cursor.execute("""
            INSERT INTO classes (
                class_name, class_code, grade, grade_code, academic_year,
                max_student_count, current_student_count, status, start_date,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
        """, (
            class_name, class_code, grade_name, grade_code, '2024-2025',
            60, len(students_in_class), 'active', date.today().isoformat()
        ))
        class_id = cursor.lastrowid
        class_id_map[class_code] = class_id
        print(f"   ✅ 创建班级: {class_code} ({grade_name} {class_name}) - {len(students_in_class)} 人")
    
    conn.commit()
    print(f"\n   共创建 {len(class_id_map)} 个班级")
    
    # 建立学生-班级关联
    print("\n🔗 建立学生-班级关联...")
    created_relations = 0
    
    for class_code, students_list in class_students.items():
        if class_code not in class_id_map:
            continue
        
        class_id = class_id_map[class_code]
        
        for student_id, student_name, grade_code in students_list:
            cursor.execute("""
                INSERT INTO student_class_relations (
                    student_id, class_id, academic_year, status, join_date, is_current, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
            """, (student_id, class_id, '2024-2025', 'active', date.today().isoformat(), 1))
            created_relations += 1
    
    conn.commit()
    print(f"   创建关联: {created_relations}")
    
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
    print("🎉 重建完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()
