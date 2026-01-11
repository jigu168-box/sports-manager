#!/usr/bin/env python3
"""
直接测试JOIN查询是否工作
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from database import get_db
from models import StudentClassRelation, Student, StatusEnum

def test_join_query():
    """测试JOIN查询"""
    print("=== 测试JOIN查询 ===")
    
    db = next(get_db())
    
    try:
        # 测试原始查询（应该返回大数字）
        original_count = db.query(StudentClassRelation).filter(
            StudentClassRelation.class_id == 1,
            StudentClassRelation.is_current == 1
        ).count()
        print(f"原始查询（class_id=1）: {original_count}")
        
        # 测试JOIN查询（应该返回0）
        join_count = db.query(StudentClassRelation).join(
            Student, StudentClassRelation.student_id == Student.id
        ).filter(
            StudentClassRelation.class_id == 1,
            StudentClassRelation.is_current == 1,
            Student.status == StatusEnum.active
        ).count()
        print(f"JOIN查询（class_id=1）: {join_count}")
        
        # 检查Student表
        student_total = db.query(Student).count()
        print(f"Student表总数: {student_total}")
        
        if student_total > 0:
            active_students = db.query(Student).filter(Student.status == StatusEnum.active).count()
            print(f"活跃学生数: {active_students}")
        
    except Exception as e:
        print(f"查询失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_join_query()