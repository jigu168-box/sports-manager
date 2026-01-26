#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""调试检查 item_scores 读取问题"""
import sqlite3
import json
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(PROJECT_ROOT, 'sports_teaching.db')

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

print("=== 检查 item_scores 数据和类型 ===\n")

cur.execute("""
    SELECT id, item_scores, typeof(item_scores) 
    FROM physical_tests 
    WHERE item_scores IS NOT NULL 
    LIMIT 5
""")

for row in cur.fetchall():
    test_id, item_scores, type_of = row
    print(f"ID={test_id}, type={type_of}")
    
    if item_scores:
        print(f"  原始类型: {type(item_scores)}")
        
        # 检查是否需要JSON解析
        if isinstance(item_scores, str):
            try:
                parsed = json.loads(item_scores)
                print(f"  解析后类型: {type(parsed)}")
                print(f"  keys: {list(parsed.keys())}")
                
                # 检查 run_50m 和 sit_and_reach
                run_50m = parsed.get('run_50m', {})
                sit_reach = parsed.get('sit_and_reach', {})
                print(f"  run_50m: {run_50m}")
                print(f"  sit_and_reach: {sit_reach}")
            except Exception as e:
                print(f"  解析错误: {e}")
        elif isinstance(item_scores, dict):
            print(f"  已经是dict, keys: {list(item_scores.keys())}")
        else:
            print(f"  未知类型: {type(item_scores)}")
    print()

conn.close()
