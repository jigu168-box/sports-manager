# -*- coding: utf-8 -*-
# 诊断：检查迎面接力的event配置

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

# 检查迎面接力的完整配置
print("[1] 迎面接力的完整Event配置:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        id, name, event_type, gender, team_size, max_participants,
        max_participants_per_class_male, max_participants_per_class_female,
        scheduling_rules
    FROM events
    WHERE name = '迎面接力'
"""))

for row in result:
    print(f"  id: {row[0]}")
    print(f"  name: {row[1]}")
    print(f"  event_type: {row[2]}")
    print(f"  gender: {row[3]}")
    print(f"  team_size: {row[4]}")
    print(f"  max_participants: {row[5]}")
    print(f"  max_participants_per_class_male: {row[6]}")
    print(f"  max_participants_per_class_female: {row[7]}")
    print(f"  scheduling_rules: {row[8]}")

# 检查迎面接力的赛程中 gender 字段
print("\n\n[2] 迎面接力赛程的gender统计:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        s.gender,
        COUNT(*) as count
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE e.name = '迎面接力'
    GROUP BY s.gender
"""))

for row in result:
    print(f"  gender='{row[0]}': {row[1]} 条赛程")

session.close()
print("\n诊断完成！")
