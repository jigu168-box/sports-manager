#!/usr/bin/env python3
"""
测试新字段的处理
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from database import SessionLocal
from models import Student
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_student_fields():
    """测试学生字段"""
    db = SessionLocal()
    try:
        # 查询最新创建的学生
        student = db.query(Student).filter(Student.student_no == "TEST004").first()
        
        if student:
            logger.info("📊 学生字段测试:")
            logger.info(f"  ID: {student.id}")
            logger.info(f"  学籍号: {student.student_no}")
            logger.info(f"  教育ID: {getattr(student, 'education_id', 'N/A')}")
            logger.info(f"  姓名: {student.real_name}")
            logger.info(f"  性别: {student.gender}")
            logger.info(f"  出生日期: {student.birth_date}")
            logger.info(f"  民族: {getattr(student, 'ethnicity', 'N/A')}")
            logger.info(f"  家庭住址: {getattr(student, 'home_address', 'N/A')}")
            
            # 测试辅助函数
            from simple_fastapi import get_student_home_address, calculate_age
            
            home_address = get_student_home_address(db, student.id)
            age = calculate_age(student.birth_date)
            
            logger.info(f"  辅助函数 - 家庭住址: '{home_address}'")
            logger.info(f"  辅助函数 - 年龄: {age}")
            
        else:
            logger.error("❌ 未找到测试学生")
            
    except Exception as e:
        logger.error(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_student_fields()