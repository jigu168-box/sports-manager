#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
添加run_50m_8x列到physical_tests表
"""

import sqlite3

def add_column():
    """添加run_50m_8x列"""
    try:
        conn = sqlite3.connect('sports-api/sports_teaching.db')
        cursor = conn.cursor()
        
        # 检查列是否已存在
        cursor.execute('PRAGMA table_info(physical_tests)')
        columns = [row[1] for row in cursor.fetchall()]
        
        print(f'检查run_50m_8x列: {"run_50m_8x" in columns}')
        
        if 'run_50m_8x' not in columns:
            cursor.execute('ALTER TABLE physical_tests ADD COLUMN run_50m_8x REAL')
            conn.commit()
            print('✓ 成功添加run_50m_8x列')
        else:
            print('run_50m_8x列已存在')
        
        conn.close()
            
    except Exception as e:
        print(f'错误: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    add_column()
