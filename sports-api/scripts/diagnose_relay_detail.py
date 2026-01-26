# -*- coding: utf-8 -*-
# 诊断：检查迎面接力的赛程详情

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

# 检查迎面接力的赛程详情
print("[1] 迎面接力赛程详情 (查看每组的班级分布):")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        s.id,
        s.group_name,
        s.grade,
        s.gender,
        s.lane_assignments
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE e.name = '迎面接力'
    ORDER BY s.grade, s.gender, s.id
    LIMIT 15
"""))

for row in result:
    print(f"\n赛程ID: {row[0]}, 组别: {row[1]}, 年级: {row[2]}, 性别: {row[3]}")
    if row[4]:
        try:
            lanes = json.loads(row[4])
            classes = set()
            for lane in lanes:
                classes.add(lane.get('class_name', '?'))
            print(f"  道次数: {len(lanes)}, 包含班级: {classes}")
            for i, lane in enumerate(lanes[:4]):
                print(f"    道次{i+1}: {lane.get('student_name')} ({lane.get('class_name')}) - {lane.get('athlete_number')}")
        except Exception as e:
            print(f"  解析失败: {e}")

# 检查沙包投掷的赛程详情
print("\n\n[2] 沙包投掷赛程详情 (查看每组的班级分布):")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        s.id,
        s.group_name,
        s.grade,
        s.gender,
        s.lane_assignments
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE e.name = '沙包投掷'
    ORDER BY s.id
    LIMIT 5
"""))

for row in result:
    print(f"\n赛程ID: {row[0]}, 组别: {row[1]}, 年级: {row[2]}, 性别: {row[3]}")
    if row[4]:
        try:
            lanes = json.loads(row[4])
            classes = set()
            for lane in lanes:
                classes.add(lane.get('class_name', '?'))
            print(f"  道次数: {len(lanes)}, 包含班级: {classes}")
            for i, lane in enumerate(lanes[:8]):
                print(f"    道次{i+1}: {lane.get('student_name')} ({lane.get('class_name')}) - {lane.get('athlete_number')}")
        except Exception as e:
            print(f"  解析失败: {e}")

session.close()
print("\n诊断完成！")
