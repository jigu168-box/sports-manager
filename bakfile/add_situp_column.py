#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
添加sit_up列到physical_tests表
"""

import sys
import os
sys.path.append('sports-api')

# 切换到sports-api目录
os.chdir('sports-api')

from database import engine
from sqlalchemy import text

def add_situp_column():
    """添加sit_up列"""
    try:
        with engine.connect() as conn:
            # 检查列是否已存在
            result = conn.execute(text("PRAGMA table_info(physical_tests)"))
            columns = [row[1] for row in result]
            
            print(f"当前physical_tests表的列: {columns}")
            
            if 'sit_up' in columns:
                print("sit_up列已存在")
                return
            
            # 添加列
            conn.execute(text("ALTER TABLE physical_tests ADD COLUMN sit_up INTEGER"))
            conn.commit()
            print("✓ 成功添加sit_up列到physical_tests表")
            
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    add_situp_column()
