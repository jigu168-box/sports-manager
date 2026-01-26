# -*- coding: utf-8 -*-
# 深度诊断脚本：检查赛程表中lane_assignments的年级数据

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

# 1. 详细检查赛程的 lane_assignments
print("[1] 详细检查赛程表中的 lane_assignments 数据:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        s.id,
        e.name as event_name,
        s.group_name,
        s.grade as schedule_grade,
        s.lane_assignments
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE s.lane_assignments IS NOT NULL
    ORDER BY e.name, s.id
"""))

schedules_by_event = {}
for row in result:
    event_name = row[1]
    if event_name not in schedules_by_event:
        schedules_by_event[event_name] = []
    schedules_by_event[event_name].append({
        'id': row[0],
        'group_name': row[2],
        'schedule_grade': row[3],
        'lane_assignments': row[4]
    })

for event_name, schedules in schedules_by_event.items():
    print(f"\n项目: {event_name}")
    print("-" * 60)
    
    for sch in schedules:
        print(f"  赛程ID: {sch['id']}, 组别: {sch['group_name']}, 赛程年级字段: {sch['schedule_grade']}")
        
        if sch['lane_assignments']:
            try:
                lanes = json.loads(sch['lane_assignments'])
                # 检查每个道次中的年级
                grades_found = {}
                for lane in lanes:
                    if isinstance(lane, dict):
                        grade = lane.get('grade', '(无)')
                        student_name = lane.get('student_name', lane.get('class_name', '?'))
                        class_name = lane.get('class_name', '?')
                        
                        if grade not in grades_found:
                            grades_found[grade] = []
                        grades_found[grade].append(f"{student_name}({class_name})")
                
                # 显示年级分布
                for grade, students in grades_found.items():
                    print(f"    年级'{grade}': {len(students)}人")
                    if len(students) <= 5:
                        for s in students:
                            print(f"      - {s}")
            except Exception as e:
                print(f"    [ERROR] 解析失败: {e}")

# 2. 检查Event表中的grade_range配置
print("\n\n[2] 比赛项目的年级范围配置:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        id,
        name,
        grade_range,
        gender
    FROM events
    ORDER BY id
"""))

for row in result:
    print(f"  项目ID: {row[0]}, 名称: {row[1]}, 年级范围: {row[2]}, 性别: {row[3]}")

# 3. 检查一年级相关的数据
print("\n\n[3] 检查是否有一年级相关的报名或赛程数据:")
print("=" * 80)

# 检查一年级报名
result = session.execute(text("""
    SELECT COUNT(*) FROM registrations WHERE grade = '一年级'
"""))
count = result.scalar()
print(f"  一年级报名记录数: {count}")

# 检查一年级赛程
result = session.execute(text("""
    SELECT COUNT(*) FROM schedules WHERE grade = '一年级'
"""))
count = result.scalar()
print(f"  一年级赛程记录数: {count}")

# 检查lane_assignments中包含一年级的记录
result = session.execute(text("""
    SELECT 
        s.id,
        e.name,
        s.lane_assignments
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE s.lane_assignments LIKE '%一年级%'
"""))
rows = list(result)
print(f"  lane_assignments中包含'一年级'的赛程数: {len(rows)}")
for row in rows[:5]:
    print(f"    赛程ID: {row[0]}, 项目: {row[1]}")

# 4. 检查二年级学生数据
print("\n\n[4] 二年级学生数据分析:")
print("=" * 80)

result = session.execute(text("""
    SELECT 
        r.student_id,
        r.student_name,
        r.grade,
        r.class_name,
        e.name as event_name
    FROM registrations r
    JOIN events e ON r.event_id = e.id
    WHERE r.grade = '二年级'
    ORDER BY r.class_name, r.student_name
    LIMIT 20
"""))

print("  二年级报名学生样本:")
for row in result:
    print(f"    {row[1]} - 年级: {row[2]}, 班级: {row[3]}, 项目: {row[4]}")

session.close()

print("\n" + "=" * 80)
print("深度诊断完成！")
