# -*- coding: utf-8 -*-
# 诊断：检查不同年级学生的运动员编号格式

import sys
import os
import io
import json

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

# 检查各年级学生的运动员编号
print("[1] 各年级学生的运动员编号样本:")
print("=" * 80)

grades = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']

for grade in grades:
    result = session.execute(text("""
        SELECT 
            student_name,
            grade,
            class_name,
            athlete_number
        FROM registrations
        WHERE grade = :grade
        ORDER BY athlete_number
        LIMIT 5
    """), {"grade": grade})
    
    rows = list(result)
    if rows:
        print(f"\n{grade}:")
        for row in rows:
            print(f"  学生: {row[0]}, 班级: {row[2]}, 运动员编号: {row[3]}")

# 检查二年级学生的运动员编号详情
print("\n\n[2] 二年级学生运动员编号首位分布:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        athlete_number,
        COUNT(*) as count
    FROM registrations
    WHERE grade = '二年级' AND athlete_number IS NOT NULL
    GROUP BY SUBSTR(athlete_number, 1, 1)
    ORDER BY SUBSTR(athlete_number, 1, 1)
"""))

for row in result:
    print(f"  编号首位 '{row[0][0] if row[0] else '?'}': {row[1]} 条记录")

# 详细查看二年级编号
print("\n[3] 二年级学生运动员编号详情（首位分组）:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        student_name,
        class_name,
        athlete_number
    FROM registrations
    WHERE grade = '二年级' AND athlete_number IS NOT NULL
    ORDER BY athlete_number
    LIMIT 20
"""))

for row in result:
    first_char = row[2][0] if row[2] else '?'
    print(f"  {row[0]} ({row[1]}): 编号={row[2]}, 首位={first_char}")

session.close()
print("\n诊断完成！")
