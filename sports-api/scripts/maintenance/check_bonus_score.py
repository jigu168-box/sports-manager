#!/usr/bin/env python3
"""检查加分是否正确存储"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database import SessionLocal
from sqlalchemy import text

db = SessionLocal()

# 检查六年级的加分情况
result = db.execute(text('''
    SELECT pt.id, s.real_name, pt.total_score, pt.bonus_score, pt.grade,
           json_extract(pt.item_scores, '$.skip_rope.score') as skip_rope_score
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade_code = '16'
    LIMIT 10
''')).fetchall()

print("六年级加分情况:")
for r in result:
    print(f"ID: {r[0]}, 姓名: {r[1]}, 综合分: {r[2]}, 加分: {r[3]}, 等级: {r[4]}, 跳绳得分: {r[5]}")

# 检查 bonus_score 列是否存在
print("\n检查 physical_tests 表结构:")
result = db.execute(text("PRAGMA table_info(physical_tests)")).fetchall()
for col in result:
    if 'score' in col[1].lower() or 'bonus' in col[1].lower():
        print(f"  列名: {col[1]}, 类型: {col[2]}")

db.close()
