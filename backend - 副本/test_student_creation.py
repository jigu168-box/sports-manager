#!/usr/bin/env python3
"""
测试学生创建功能，验证教育ID字段
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from database import SessionLocal
from models import Student
from schemas import StudentCreate
from crud import student_crud
from datetime import date
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_student_creation_with_education_id():
    """测试带教育ID的学生创建"""
    db = SessionLocal()
    try:
        # 创建测试学生数据
        test_student = StudentCreate(
            student_no="TEST001",
            education_id="EDU2026001",  # 用户提供的教育ID
            real_name="测试学生",
            gender="male",
            birth_date=date(2010, 1, 1),
            enrollment_date=date.today()
        )
        
        logger.info("📝 创建测试学生...")
        logger.info(f"  学籍号: {test_student.student_no}")
        logger.info(f"  教育ID: {test_student.education_id}")
        logger.info(f"  姓名: {test_student.real_name}")
        
        # 创建学生
        new_student = student_crud.create_student(db, test_student)
        
        logger.info("✅ 学生创建成功")
        logger.info(f"  数据库ID: {new_student.id}")
        logger.info(f"  学籍号: {new_student.student_no}")
        logger.info(f"  教育ID: {new_student.education_id}")
        logger.info(f"  姓名: {new_student.real_name}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 学生创建失败: {e}")
        return False
    finally:
        db.close()

def test_student_creation_without_education_id():
    """测试不带教育ID的学生创建"""
    db = SessionLocal()
    try:
        # 创建测试学生数据（不提供教育ID）
        test_student = StudentCreate(
            student_no="TEST002",
            real_name="测试学生2",
            gender="female",
            birth_date=date(2010, 2, 1),
            enrollment_date=date.today()
        )
        
        logger.info("📝 创建测试学生（无教育ID）...")
        logger.info(f"  学籍号: {test_student.student_no}")
        logger.info(f"  教育ID: {test_student.education_id}")
        logger.info(f"  姓名: {test_student.real_name}")
        
        # 创建学生
        new_student = student_crud.create_student(db, test_student)
        
        logger.info("✅ 学生创建成功")
        logger.info(f"  数据库ID: {new_student.id}")
        logger.info(f"  学籍号: {new_student.student_no}")
        logger.info(f"  教育ID: {new_student.education_id}")
        logger.info(f"  姓名: {new_student.real_name}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 学生创建失败: {e}")
        return False
    finally:
        db.close()

def test_api_response_format():
    """测试API响应格式"""
    db = SessionLocal()
    try:
        # 获取刚创建的学生
        students = db.query(Student).filter(Student.student_no.in_(["TEST001", "TEST002"])).all()
        
        logger.info("📊 测试API响应格式...")
        
        for student in students:
            # 模拟API响应格式
            from simple_fastapi import get_student_grade, get_student_class_name, get_student_education_id
            
            api_response = {
                "id": student.id,
                "name": student.real_name,
                "gender": student.gender.value if hasattr(student.gender, 'value') else str(student.gender),
                "grade": get_student_grade(db, student.id),
                "className": get_student_class_name(db, student.id),
                "educationId": student.student_no,  # 学籍号
                "studentId": get_student_education_id(db, student.id),  # 教育ID
                "status": student.status.value if hasattr(student.status, 'value') else str(student.status),
                "birthDate": student.birth_date.isoformat() if student.birth_date else None,
                "createdAt": student.created_at.strftime("%Y-%m-%d")
            }
            
            logger.info(f"  学生: {api_response['name']}")
            logger.info(f"    学籍号 (educationId): {api_response['educationId']}")
            logger.info(f"    教育ID (studentId): {api_response['studentId']}")
            logger.info(f"    年级: {api_response['grade']}")
            logger.info(f"    班级: {api_response['className']}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ API响应测试失败: {e}")
        return False
    finally:
        db.close()

def cleanup_test_data():
    """清理测试数据"""
    db = SessionLocal()
    try:
        # 删除测试学生
        test_students = db.query(Student).filter(Student.student_no.in_(["TEST001", "TEST002"])).all()
        
        for student in test_students:
            db.delete(student)
        
        db.commit()
        logger.info(f"🧹 清理了 {len(test_students)} 个测试学生")
        
    except Exception as e:
        logger.error(f"❌ 清理测试数据失败: {e}")
    finally:
        db.close()

def main():
    """主函数"""
    logger.info("🚀 开始测试学生创建功能...")
    
    success = True
    
    # 1. 测试带教育ID的学生创建
    if not test_student_creation_with_education_id():
        success = False
    
    # 2. 测试不带教育ID的学生创建
    if not test_student_creation_without_education_id():
        success = False
    
    # 3. 测试API响应格式
    if not test_api_response_format():
        success = False
    
    # 4. 清理测试数据
    cleanup_test_data()
    
    if success:
        logger.info("🎉 所有测试通过！")
        return True
    else:
        logger.error("❌ 部分测试失败！")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)