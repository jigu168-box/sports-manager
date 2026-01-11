#!/usr/bin/env python3
"""
调试导入结果 - 检查学生和班级数据
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from backend.database import get_db, engine
from backend.models import Student, Class, StudentClassRelation
import json

def debug_import_result():
    """检查导入后的数据状态"""
    print("🔍 调试导入结果...")
    
    # 创建数据库会话
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 1. 检查学生数据
        print("\n👥 检查学生数据:")
        students = db.query(Student).limit(5).all()
        student_count = db.query(Student).count()
        print(f"学生总数: {student_count}")
        
        if students:
            print("前5个学生的数据:")
            for student in students:
                print(f"  - ID: {student.id}")
                print(f"    姓名: {student.real_name}")
                print(f"    学籍号: {student.student_no}")
                print(f"    状态: {student.status}")
                print(f"    创建时间: {student.created_at}")
                print()
        
        # 2. 检查班级数据
        print("\n🏫 检查班级数据:")
        classes = db.query(Class).all()
        class_count = db.query(Class).count()
        print(f"班级总数: {class_count}")
        
        if classes:
            print("所有班级:")
            for cls in classes:
                print(f"  - ID: {cls.id}")
                print(f"    班级名称: {cls.class_name}")
                print(f"    班级编号: {cls.class_code}")
                print(f"    年级编号: {cls.grade_code}")
                print(f"    年级: {cls.grade}")
                print(f"    创建时间: {cls.created_at}")
                print()
        else:
            print("❌ 没有找到任何班级数据！")
        
        # 3. 检查学生-班级关联
        print("\n🔗 检查学生-班级关联:")
        relations = db.query(StudentClassRelation).limit(10).all()
        relation_count = db.query(StudentClassRelation).count()
        print(f"关联总数: {relation_count}")
        
        if relations:
            print("前10个关联:")
            for rel in relations:
                student = db.query(Student).filter(Student.id == rel.student_id).first()
                class_obj = db.query(Class).filter(Class.id == rel.class_id).first()
                print(f"  - 学生: {student.real_name if student else 'Unknown'}")
                print(f"    班级: {class_obj.class_name if class_obj else 'Unknown'}")
                print(f"    是否当前: {rel.is_current}")
                print()
        else:
            print("❌ 没有找到任何学生-班级关联！")
        
        # 4. 检查未分配班级的学生
        print("\n❓ 检查未分配班级的学生:")
        unassigned_students = db.query(Student).outerjoin(
            StudentClassRelation,
            (Student.id == StudentClassRelation.student_id) & 
            (StudentClassRelation.is_current == 1)
        ).filter(StudentClassRelation.student_id.is_(None)).limit(5).all()
        
        unassigned_count = db.query(Student).outerjoin(
            StudentClassRelation,
            (Student.id == StudentClassRelation.student_id) & 
            (StudentClassRelation.is_current == 1)
        ).filter(StudentClassRelation.student_id.is_(None)).count()
        
        print(f"未分配班级的学生数: {unassigned_count}")
        
        if unassigned_students:
            print("前5个未分配学生:")
            for student in unassigned_students:
                print(f"  - {student.real_name} (学籍号: {student.student_no})")
        
        # 5. 分析学籍号格式
        print("\n📋 分析学籍号格式:")
        if students:
            student_nos = [s.student_no for s in students if s.student_no]
            print("学籍号样例:")
            for i, no in enumerate(student_nos[:5]):
                if no and len(no) >= 5:
                    grade_part = no[1:3] if no.startswith('G') else no[:2]
                    print(f"  - {no} -> 年级部分: {grade_part}")
                else:
                    print(f"  - {no} -> 格式异常")
        
        return {
            'student_count': student_count,
            'class_count': class_count,
            'relation_count': relation_count,
            'unassigned_count': unassigned_count
        }
        
    except Exception as e:
        print(f"❌ 检查失败: {e}")
        return None
    finally:
        db.close()

if __name__ == "__main__":
    debug_import_result()