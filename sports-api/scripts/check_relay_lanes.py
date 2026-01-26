# -*- coding: utf-8 -*-
# 检查4x50米接力的lane_assignments数据结构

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

# 查看4x50米接力的赛程数据
result = session.execute(text("""
    SELECT s.id, s.lane_assignments, s.heat_number, e.name
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE e.name LIKE '%4%50%接力%'
    LIMIT 1
"""))

row = result.fetchone()
if row:
    print(f"项目: {row[3]}, 赛程ID: {row[0]}, 组号: {row[2]}")
    if row[1]:
        assignments = json.loads(row[1]) if isinstance(row[1], str) else row[1]
        print(f"总人数: {len(assignments)}")
        print("\n前5条数据:")
        for i, a in enumerate(assignments[:5]):
            print(f"  [{i}] lane={a.get('lane')}, name={a.get('student_name')}, class={a.get('class_name')}")

session.close()
