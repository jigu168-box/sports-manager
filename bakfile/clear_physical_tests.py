#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
清空体测记录（保留学生和班级数据）
"""

import sqlite3

def clear_tests():
    """清空体测记录"""
    try:
        conn = sqlite3.connect('sports-api/sports_teaching.db')
        cursor = conn.cursor()
        
        # 查询当前记录数
        cursor.execute('SELECT COUNT(*) FROM physical_tests')
        count = cursor.fetchone()[0]
        print(f'当前体测记录数: {count}')
        
        if count > 0:
            confirm = input(f'确定要删除所有 {count} 条体测记录吗？(输入 yes 确认): ')
            if confirm.lower() == 'yes':
                cursor.execute('DELETE FROM physical_tests')
                conn.commit()
                print(f'✓ 已删除 {count} 条体测记录')
            else:
                print('取消操作')
        else:
            print('没有体测记录需要删除')
        
        conn.close()
            
    except Exception as e:
        print(f'错误: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    clear_tests()
