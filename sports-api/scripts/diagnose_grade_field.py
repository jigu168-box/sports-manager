# -*- coding: utf-8 -*-
# 诊断：检查Registration对象中的grade字段

import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pathlib

db_path = pathlib.Path(__file__).parent.parent / "sports_teaching.db"
db_path_str = str(db_path.absolute()).replace("\\", "/")
DATABASE_URL = f"sqlite:///{db_path_str}"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

# 直接检查 registrations 表中的 grade 字段
print("[1] 直接查看 registrations 表中的 grade 字段:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        id,
        student_name,
        grade,
        class_name,
        status
    FROM registrations
    ORDER BY id
    LIMIT 30
"""))

for row in result:
    print(f"  ID: {row[0]}, 学生: {row[1]}, grade字段: '{row[2]}', 班级: {row[3]}, 状态: {row[4]}")

# 检查grade为空的记录
print("\n\n[2] 检查 grade 字段为空的记录数:")
print("=" * 80)

result = session.execute(text("""
    SELECT COUNT(*) FROM registrations WHERE grade IS NULL OR grade = ''
"""))
null_count = result.scalar()

result = session.execute(text("""
    SELECT COUNT(*) FROM registrations
"""))
total_count = result.scalar()

print(f"  grade为空的记录数: {null_count} / {total_count}")

# 如果有空记录，看看具体情况
if null_count > 0:
    print("\n  空grade记录样本:")
    result = session.execute(text("""
        SELECT 
            r.id,
            r.student_name,
            r.grade,
            r.class_name,
            r.student_id
        FROM registrations r
        WHERE r.grade IS NULL OR r.grade = ''
        LIMIT 10
    """))
    for row in result:
        print(f"    ID: {row[0]}, 学生: {row[1]}, grade: '{row[2]}', 班级: {row[3]}, student_id: {row[4]}")

# 检查schedules表的grade字段与lane_assignments
print("\n\n[3] 检查 schedules 表的 grade 字段来源:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        s.id,
        e.name as event_name,
        s.grade,
        s.gender,
        s.group_name
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    ORDER BY s.id
    LIMIT 20
"""))

for row in result:
    print(f"  赛程ID: {row[0]}, 项目: {row[1]}, grade字段: '{row[2]}', gender: {row[3]}, 组别: {row[4]}")

session.close()
print("\n诊断完成！")
