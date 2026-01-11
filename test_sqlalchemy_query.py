#!/usr/bin/env python3
"""
Test SQLAlchemy query for StudentClassRelation
"""

import sys
import os

# Change to backend directory to match the database path
os.chdir('backend')
sys.path.insert(0, '.')

from database import get_db
from models import StudentClassRelation, Class, Student

def test_query():
    """Test the SQLAlchemy query directly"""
    db = next(get_db())
    
    print("=== Testing SQLAlchemy query ===")
    
    # Test students 9 and 10
    for student_id in [9, 10]:
        print(f"\n--- Student {student_id} ---")
        
        # Get student
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            print(f"Student {student_id} not found")
            continue
            
        print(f"Student: {student.real_name}")
        
        # Test different query variations
        print("Query 1: is_current == True")
        relation1 = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student_id,
            StudentClassRelation.is_current == True
        ).first()
        print(f"Result: {relation1}")
        
        print("Query 2: is_current == 1")
        relation2 = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student_id,
            StudentClassRelation.is_current == 1
        ).first()
        print(f"Result: {relation2}")
        
        print("Query 3: is_current.is_(True)")
        relation3 = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student_id,
            StudentClassRelation.is_current.is_(True)
        ).first()
        print(f"Result: {relation3}")
        
        print("Query 4: All relations for this student")
        all_relations = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student_id
        ).all()
        for rel in all_relations:
            print(f"  Relation: class_id={rel.class_id}, is_current={rel.is_current} (type: {type(rel.is_current)})")
            
        # If we found a relation, get the class info
        if relation2:
            print(f"Selected relation: class_id={relation2.class_id}")
            class_obj = db.query(Class).filter(Class.id == relation2.class_id).first()
            if class_obj:
                print(f"Class: {class_obj.class_name}, Code: {class_obj.class_code}, Grade: {class_obj.grade_level}")
            else:
                print(f"Class with ID {relation2.class_id} not found")
    
    db.close()

if __name__ == "__main__":
    test_query()