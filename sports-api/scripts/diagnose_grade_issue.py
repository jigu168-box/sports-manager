# -*- coding: utf-8 -*-
# 诊断脚本：查找赛事自动编排中年级识别错误的源头
# 用于分析为什么二年级学生被识别为一年级

import sys
import os
import io

# 设置标准输出编码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pathlib

# 获取数据库路径
db_path = pathlib.Path(__file__).parent.parent / "sports_teaching.db"
db_path_str = str(db_path.absolute()).replace("\\", "/")
DATABASE_URL = f"sqlite:///{db_path_str}"

print(f"数据库路径: {db_path_str}")
print(f"数据库存在: {db_path.exists()}")
print("=" * 80)

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

# 1. 检查报名记录表中的年级分布
print("\n[1] 报名记录表(registrations)中的年级分布:")
print("-" * 40)
result = session.execute(text("""
    SELECT grade, COUNT(*) as count 
    FROM registrations 
    WHERE status != 'cancelled'
    GROUP BY grade 
    ORDER BY grade
"""))
for row in result:
    print(f"  年级: {row[0] or '(空)'}, 人数: {row[1]}")

# 2. 检查当前的学年
print("\n[2] 当前学年信息:")
print("-" * 40)
result = session.execute(text("""
    SELECT DISTINCT academic_year 
    FROM classes 
    ORDER BY academic_year DESC 
    LIMIT 3
"""))
academic_years = [row[0] for row in result]
print(f"  最近的学年: {academic_years}")

# 3. 检查班级表中的年级分布
print("\n[3] 班级表(classes)中的年级分布(按学年):")
print("-" * 40)
for year in academic_years[:2]:
    print(f"\n  学年 {year}:")
    result = session.execute(text("""
        SELECT grade, COUNT(*) as count 
        FROM classes 
        WHERE academic_year = :year
        GROUP BY grade 
        ORDER BY grade
    """), {"year": year})
    for row in result:
        print(f"    年级: {row[0]}, 班级数: {row[1]}")

# 4. 检查学生班级关系 - is_current 状态
print("\n[4] 学生班级关系(student_class_relations)中 is_current 状态:")
print("-" * 40)
result = session.execute(text("""
    SELECT 
        scr.is_current,
        c.grade,
        c.academic_year,
        COUNT(*) as count
    FROM student_class_relations scr
    JOIN classes c ON scr.class_id = c.id
    GROUP BY scr.is_current, c.grade, c.academic_year
    ORDER BY c.academic_year DESC, scr.is_current DESC, c.grade
"""))
for row in result:
    is_current_str = "Y" if row[0] else "N"
    print(f"  is_current={is_current_str}, 年级={row[1]}, 学年={row[2]}, 人数={row[3]}")

# 5. 查找有多个 is_current=True 记录的学生
print("\n[5] 拥有多个 is_current=True 记录的学生(问题数据):")
print("-" * 40)
result = session.execute(text("""
    SELECT 
        scr.student_id,
        s.real_name,
        GROUP_CONCAT(c.grade || '(' || c.academic_year || ')') as grades
    FROM student_class_relations scr
    JOIN students s ON scr.student_id = s.id
    JOIN classes c ON scr.class_id = c.id
    WHERE scr.is_current = 1
    GROUP BY scr.student_id
    HAVING COUNT(*) > 1
    LIMIT 20
"""))
rows = list(result)
if rows:
    print(f"  [WARN] 发现 {len(rows)} 名学生有多条 is_current=True 的记录:")
    for row in rows[:10]:
        print(f"    学生ID: {row[0]}, 姓名: {row[1]}, 年级记录: {row[2]}")
else:
    print("  [OK] 没有发现学生有多条 is_current=True 的记录")

# 6. 查找报名记录与当前班级年级不一致的学生
print("\n[6] 报名记录年级与当前班级年级不一致的学生:")
print("-" * 40)
result = session.execute(text("""
    SELECT 
        r.student_id,
        r.student_name,
        r.grade as registration_grade,
        c.grade as current_class_grade,
        c.academic_year,
        e.name as event_name
    FROM registrations r
    JOIN student_class_relations scr ON r.student_id = scr.student_id AND scr.is_current = 1
    JOIN classes c ON scr.class_id = c.id
    JOIN events e ON r.event_id = e.id
    WHERE r.grade != c.grade
    AND r.status != 'cancelled'
    LIMIT 30
"""))
rows = list(result)
if rows:
    print(f"  [WARN] 发现 {len(rows)} 条报名记录的年级与当前班级不一致:")
    for row in rows[:15]:
        print(f"    学生: {row[1]}, 报名年级: {row[2]}, 当前班级年级: {row[3]}({row[4]}), 项目: {row[5]}")
else:
    print("  [OK] 所有报名记录的年级与当前班级一致")

# 7. 详细分析：查看二年级学生被记录为一年级的具体情况
print("\n[7] 详细分析：报名为'一年级'但当前班级是'二年级'的学生:")
print("-" * 40)
result = session.execute(text("""
    SELECT 
        r.student_id,
        r.student_name,
        r.grade as registration_grade,
        r.class_name as registration_class,
        c.grade as current_class_grade,
        c.class_name as current_class_name,
        c.academic_year,
        e.name as event_name,
        r.registration_time
    FROM registrations r
    JOIN student_class_relations scr ON r.student_id = scr.student_id AND scr.is_current = 1
    JOIN classes c ON scr.class_id = c.id
    JOIN events e ON r.event_id = e.id
    WHERE r.grade = '一年级' AND c.grade = '二年级'
    AND r.status != 'cancelled'
    ORDER BY r.registration_time DESC
    LIMIT 20
"""))
rows = list(result)
if rows:
    print(f"  [WARN] 发现 {len(rows)} 条问题记录:")
    for row in rows:
        print(f"    学生: {row[1]}")
        print(f"      报名年级: {row[2]}, 报名班级: {row[3]}")
        print(f"      当前年级: {row[4]}, 当前班级: {row[5]} ({row[6]})")
        print(f"      项目: {row[7]}, 报名时间: {row[8]}")
        print()
else:
    print("  [OK] 没有发现此类问题")

# 8. 检查赛程表中的年级信息
print("\n[8] 赛程表(schedules)中的年级信息来源:")
print("-" * 40)
result = session.execute(text("""
    SELECT 
        s.id,
        e.name as event_name,
        s.grade as schedule_grade,
        s.lane_assignments
    FROM schedules s
    JOIN events e ON s.event_id = e.id
    WHERE s.lane_assignments IS NOT NULL
    ORDER BY s.id DESC
    LIMIT 5
"""))
rows = list(result)
for row in rows:
    print(f"  赛程ID: {row[0]}, 项目: {row[1]}, 赛程年级: {row[2] or '(空)'}")
    if row[3]:
        import json
        try:
            lanes = json.loads(row[3])
            grades_in_lanes = set()
            for lane in lanes[:5]:
                if isinstance(lane, dict) and 'grade' in lane:
                    grades_in_lanes.add(lane.get('grade'))
            print(f"    道次中的年级: {grades_in_lanes}")
        except:
            print(f"    道次数据: (无法解析)")

# 9. 查看报名时间分布
print("\n[9] 报名时间分布(分析是否在学年升级前后):")
print("-" * 40)
result = session.execute(text("""
    SELECT 
        DATE(registration_time) as reg_date,
        COUNT(*) as count
    FROM registrations
    WHERE status != 'cancelled'
    GROUP BY DATE(registration_time)
    ORDER BY DATE(registration_time) DESC
    LIMIT 10
"""))
for row in result:
    print(f"  日期: {row[0]}, 报名数: {row[1]}")

session.close()

print("\n" + "=" * 80)
print("诊断完成！")
print("=" * 80)
