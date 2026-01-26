# -*- coding: utf-8 -*-
# 诊断：比较沙包投掷和迎面接力的项目配置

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

# 比较两个项目的配置
print("[1] 两个项目的Event配置对比:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        id,
        name,
        event_type,
        gender,
        max_participants,
        max_participants_per_class_male,
        max_participants_per_class_female,
        scheduling_rules
    FROM events
    WHERE name IN ('沙包投掷', '迎面接力')
    ORDER BY name
"""))

for row in result:
    print(f"\n项目: {row[1]}")
    print(f"  ID: {row[0]}")
    print(f"  event_type: {row[2]}")
    print(f"  gender: {row[3]}")
    print(f"  max_participants: {row[4]}")
    print(f"  max_participants_per_class_male: {row[5]}")
    print(f"  max_participants_per_class_female: {row[6]}")
    print(f"  scheduling_rules: {row[7]}")

# 检查赛程中的实际分组
print("\n\n[2] 两个项目的实际赛程分组:")
print("=" * 80)

for event_name in ['沙包投掷', '迎面接力']:
    print(f"\n{event_name}:")
    result = session.execute(text("""
        SELECT 
            s.id,
            s.group_name,
            s.grade,
            s.gender,
            s.lane_assignments
        FROM schedules s
        JOIN events e ON s.event_id = e.id
        WHERE e.name = :name
        ORDER BY s.id
        LIMIT 5
    """), {"name": event_name})
    
    for row in result:
        lane_count = 0
        if row[4]:
            try:
                lanes = json.loads(row[4])
                lane_count = len(lanes)
            except:
                pass
        print(f"  赛程ID: {row[0]}, 组别: {row[1]}, 年级: {row[2]}, 性别: {row[3]}, 道次数: {lane_count}")

session.close()
print("\n诊断完成！")
