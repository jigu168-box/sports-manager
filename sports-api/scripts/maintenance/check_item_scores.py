#!/usr/bin/env python3
"""检查item_scores中是否有bonus字段"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database import SessionLocal
from sqlalchemy import text
import json

db = SessionLocal()

result = db.execute(text('''
    SELECT id, item_scores, bonus_score
    FROM physical_tests
    WHERE id = 673
''')).fetchone()

print("ID:", result[0])
print("bonus_score:", result[2])
print("\nitem_scores:")
item_scores = json.loads(result[1]) if result[1] else {}
for key, value in item_scores.items():
    print(f"  {key}: {value}")

# 检查是否有bonus字段
print("\n检查bonus字段:")
for key, value in item_scores.items():
    if isinstance(value, dict):
        if 'bonus' in value:
            print(f"  ✅ {key} has bonus: {value['bonus']}")
        else:
            print(f"  ❌ {key} missing bonus field")

db.close()
