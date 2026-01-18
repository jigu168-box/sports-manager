#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
修复数据库中年级格式不一致的问题
"""

import sys
sys.path.append('sports-api')

from sqlalchemy.orm import Session
from database import engine, SessionLocal
from models_national_standards import NationalStandardItem

def fix_grade_format():
    """修复年级格式"""
    db = SessionLocal()
    
    try:
        # 查找所有年级格式不正确的记录
        items = db.query(NationalStandardItem).all()
        
        fixed_count = 0
        for item in items:
            old_grade = item.grade
            new_grade = old_grade
            
            # 修复小学年级格式
            if old_grade in ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级']:
                new_grade = f'小学{old_grade}'
            # 修复初中年级格式
            elif old_grade in ['初一', '初二', '初三']:
                new_grade = f'初中{old_grade}'
            # 修复高中年级格式
            elif old_grade in ['高一', '高二', '高三']:
                new_grade = f'高中{old_grade}'
            
            if old_grade != new_grade:
                print(f"修复: {item.item_name} - {old_grade} → {new_grade} ({item.gender})")
                item.grade = new_grade
                fixed_count += 1
        
        if fixed_count > 0:
            db.commit()
            print(f"\n✓ 成功修复 {fixed_count} 条记录的年级格式")
        else:
            print("所有记录的年级格式都正确")
        
    except Exception as e:
        db.rollback()
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    fix_grade_format()
