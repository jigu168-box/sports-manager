# -*- coding: utf-8 -*-
# 检查数据库中 lane_assignments 的原始 JSON 内容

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

# 检查 lane_assignments 的原始 JSON
print("[1] 检查 lane_assignments 的原始 JSON 内容:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        s.id,
        e.name as event_name,
        s.lane_assignments
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE s.lane_assignments IS NOT NULL
    ORDER BY s.id
    LIMIT 3
"""))

for row in result:
    print(f"\n赛程ID: {row[0]}, 项目: {row[1]}")
    print("-" * 60)
    if row[2]:
        try:
            lanes = json.loads(row[2])
            print(f"lane_assignments 内容 (解析后):")
            for i, lane in enumerate(lanes[:3]):
                print(f"  道次{i+1}: {json.dumps(lane, ensure_ascii=False, indent=4)}")
        except Exception as e:
            print(f"解析失败: {e}")
            print(f"原始内容: {row[2][:500]}")

# 检查单个 Registration，确认 grade 字段有值
print("\n\n[2] 确认 Registration ORM 对象中的 grade 字段:")
print("=" * 80)

# 使用 ORM 查询
from models_sports_meet import Registration

regs = session.query(Registration).limit(5).all()
for reg in regs:
    print(f"  Registration ID: {reg.id}")
    print(f"    student_name: {reg.student_name}")
    print(f"    grade: '{reg.grade}'")
    print(f"    class_name: {reg.class_name}")
    print()

session.close()
print("诊断完成！")
