#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查体测记录数据
"""

import sys
sys.path.append('sports-api')

from database import SessionLocal
from models import PhysicalTest

def check_tests():
    db = SessionLocal()
    
    try:
        # 查询总数
        count = db.query(PhysicalTest).count()
        print(f'体测记录总数: {count}')
        
        if count > 0:
            # 查看前3条记录
            tests = db.query(PhysicalTest).limit(3).all()
            print('\n前3条记录:')
            for t in tests:
                print(f'  ID:{t.id}, 学生ID:{t.student_id}, 跳绳:{t.skip_rope}, 仰卧起坐:{getattr(t, "sit_up", "字段不存在")}')
            
            # 检查模型是否有sit_up字段
            print('\nPhysicalTest模型字段:')
            print([c.name for c in PhysicalTest.__table__.columns])
        
    finally:
        db.close()

if __name__ == "__main__":
    check_tests()
