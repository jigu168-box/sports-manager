# -*- coding: utf-8 -*-
# 诊断：检查lane_assignments中的athlete_number和年级对应关系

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

# 检查赛程表中grade为二年级的lane_assignments
print("[1] 赛程表中 grade='二年级' 的 lane_assignments 内容:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        s.id,
        e.name as event_name,
        s.grade,
        s.lane_assignments
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE s.grade = '二年级'
    LIMIT 3
"""))

for row in result:
    print(f"\n赛程ID: {row[0]}, 项目: {row[1]}, 赛程grade字段: {row[2]}")
    if row[3]:
        try:
            lanes = json.loads(row[3])
            for i, lane in enumerate(lanes[:5]):
                athlete_num = lane.get('athlete_number', '(无)')
                class_name = lane.get('class_name', '(无)')
                first_char = athlete_num[0] if athlete_num and athlete_num != '(无)' else '?'
                print(f"  道次{i+1}: 编号={athlete_num}, 首位={first_char}, 班级={class_name}")
        except Exception as e:
            print(f"  解析失败: {e}")

# 检查赛程表的grade字段来源
print("\n\n[2] 赛程表grade字段值分布:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        grade,
        COUNT(*) as count
    FROM schedules
    GROUP BY grade
    ORDER BY grade
"""))

for row in result:
    print(f"  grade='{row[0] or '(空)'}': {row[1]} 条记录")

# 检查是否有grade字段为空的赛程
print("\n\n[3] 检查grade字段为空或不完整的赛程:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        s.id,
        e.name as event_name,
        s.grade,
        s.gender
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE s.grade IS NULL OR s.grade = ''
    LIMIT 10
"""))

rows = list(result)
if rows:
    print(f"  发现 {len(rows)} 条 grade 为空的赛程:")
    for row in rows:
        print(f"    ID: {row[0]}, 项目: {row[1]}, grade: '{row[2]}', gender: {row[3]}")
else:
    print("  所有赛程的 grade 字段都有值")

session.close()
print("\n诊断完成！")
