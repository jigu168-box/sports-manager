#!/usr/bin/env python3
"""
体育教学辅助系统 - 数据库初始化脚本
用于创建数据库表和初始数据
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
from models import User, Student, Class, PhysicalTest, School
from schemas import UserCreate, StudentCreate, ClassCreate
from auth import AuthService
from config import settings
import logging
from datetime import date, datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_tables():
    """创建所有数据库表"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ 数据库表创建成功")
        return True
    except Exception as e:
        logger.error(f"❌ 数据库表创建失败: {e}")
        return False

def create_default_school(db: Session):
    """创建默认学校"""
    try:
        # 检查是否已存在学校
        existing_school = db.query(School).first()
        if existing_school:
            logger.info(f"✅ 学校已存在: {existing_school.school_name}")
            return existing_school
        
        # 创建默认学校
        school = School(
            school_name="体育教学示范学校",
            school_code="DEMO001",
            address="示例地址",
            contact_info="联系电话：010-12345678",
            website="https://demo-school.com"
        )
        
        db.add(school)
        db.commit()
        db.refresh(school)
        
        logger.info(f"✅ 默认学校创建成功: {school.school_name}")
        return school
        
    except Exception as e:
        logger.error(f"❌ 创建默认学校失败: {e}")
        db.rollback()
        return None

def create_default_admin(db: Session, school_id: int):
    """创建默认管理员用户"""
    try:
        # 检查管理员是否已存在
        existing_admin = db.query(User).filter(User.username == "admin").first()
        if existing_admin:
            logger.info("✅ 管理员用户已存在")
            return existing_admin
        
        # 创建管理员用户
        admin_data = UserCreate(
            username="admin",
            email="admin@school.com",
            real_name="系统管理员",
            password="admin123",  # 生产环境需要修改
            role="admin"
        )
        
        hashed_password = AuthService.get_password_hash(admin_data.password)
        admin_user = User(
            username=admin_data.username,
            email=admin_data.email,
            real_name=admin_data.real_name,
            role=admin_data.role,
            hashed_password=hashed_password,
            school_id=school_id,
            status="active"
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        logger.info("✅ 默认管理员用户创建成功")
        logger.warning("⚠️  请及时修改默认密码！用户名: admin, 密码: admin123")
        return admin_user
        
    except Exception as e:
        logger.error(f"❌ 创建管理员用户失败: {e}")
        db.rollback()
        return None

def create_default_teacher(db: Session, school_id: int):
    """创建默认教师用户"""
    try:
        # 检查教师是否已存在
        existing_teacher = db.query(User).filter(User.username == "teacher").first()
        if existing_teacher:
            logger.info("✅ 教师用户已存在")
            return existing_teacher
        
        # 创建教师用户
        teacher_data = UserCreate(
            username="teacher",
            email="teacher@school.com",
            real_name="体育老师",
            password="teacher123",
            role="teacher"
        )
        
        hashed_password = AuthService.get_password_hash(teacher_data.password)
        teacher_user = User(
            username=teacher_data.username,
            email=teacher_data.email,
            real_name=teacher_data.real_name,
            role=teacher_data.role,
            hashed_password=hashed_password,
            school_id=school_id,
            status="active"
        )
        
        db.add(teacher_user)
        db.commit()
        db.refresh(teacher_user)
        
        logger.info("✅ 默认教师用户创建成功")
        return teacher_user
        
    except Exception as e:
        logger.error(f"❌ 创建教师用户失败: {e}")
        db.rollback()
        return None

def create_sample_classes(db: Session, school_id: int):
    """创建示例班级"""
    try:
        # 检查是否已有班级
        existing_classes = db.query(Class).count()
        if existing_classes > 0:
            logger.info(f"✅ 班级已存在 ({existing_classes}个)")
            return
        
        # 创建示例班级
        sample_classes = [
            {
                "class_name": "一年级1班",
                "grade": "一年级",
                "grade_level": 1,
                "academic_year": "2025-2026",
                "class_teacher_name": "王老师",
                "assistant_teacher_name": "李老师"
            },
            {
                "class_name": "一年级2班", 
                "grade": "一年级",
                "grade_level": 1,
                "academic_year": "2025-2026",
                "class_teacher_name": "张老师",
                "assistant_teacher_name": "刘老师"
            },
            {
                "class_name": "二年级1班",
                "grade": "二年级", 
                "grade_level": 2,
                "academic_year": "2025-2026",
                "class_teacher_name": "陈老师",
                "assistant_teacher_name": "赵老师"
            }
        ]
        
        for class_data in sample_classes:
            class_obj = Class(
                school_id=school_id,
                start_date=date.today(),
                **class_data
            )
            db.add(class_obj)
        
        db.commit()
        logger.info(f"✅ 创建了 {len(sample_classes)} 个示例班级")
        
    except Exception as e:
        logger.error(f"❌ 创建示例班级失败: {e}")
        db.rollback()

def create_sample_students(db: Session):
    """创建示例学生"""
    try:
        # 检查是否已有学生
        existing_students = db.query(Student).count()
        if existing_students > 0:
            logger.info(f"✅ 学生已存在 ({existing_students}个)")
            return
        
        # 创建示例学生
        sample_students = [
            {
                "student_no": "20250001",
                "real_name": "张三",
                "gender": "male",
                "birth_date": date(2017, 1, 15),
                "enrollment_date": date(2024, 9, 1)
            },
            {
                "student_no": "20250002", 
                "real_name": "李四",
                "gender": "female",
                "birth_date": date(2017, 3, 20),
                "enrollment_date": date(2024, 9, 1)
            },
            {
                "student_no": "20250003",
                "real_name": "王五",
                "gender": "male", 
                "birth_date": date(2016, 5, 10),
                "enrollment_date": date(2024, 9, 1)
            },
            {
                "student_no": "20250004",
                "real_name": "赵六",
                "gender": "female",
                "birth_date": date(2017, 7, 8),
                "enrollment_date": date(2024, 9, 1)
            }
        ]
        
        for student_data in sample_students:
            student = Student(**student_data)
            db.add(student)
        
        db.commit()
        logger.info(f"✅ 创建了 {len(sample_students)} 个示例学生")
        
    except Exception as e:
        logger.error(f"❌ 创建示例学生失败: {e}")
        db.rollback()

def init_database():
    """初始化数据库"""
    logger.info("🚀 开始初始化数据库...")
    
    # 创建数据库表
    if not create_tables():
        return False
    
    # 创建数据库会话
    db = SessionLocal()
    
    try:
        # 创建默认学校
        school = create_default_school(db)
        if not school:
            return False
        
        # 创建默认用户
        admin_user = create_default_admin(db, school.id)
        teacher_user = create_default_teacher(db, school.id)
        
        if not admin_user:
            return False
        
        # 创建示例数据
        create_sample_classes(db, school.id)
        create_sample_students(db)
        
        logger.info("🎉 数据库初始化完成！")
        logger.info("=" * 50)
        logger.info("📋 默认账号信息：")
        logger.info("   管理员 - 用户名: admin, 密码: admin123")
        logger.info("   教师   - 用户名: teacher, 密码: teacher123")
        logger.info("=" * 50)
        logger.warning("⚠️  生产环境请立即修改默认密码！")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 数据库初始化失败: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    print("=" * 60)
    print("🏫 体育教学辅助系统 - 数据库初始化")
    print("=" * 60)
    
    success = init_database()
    
    if success:
        print("\n✅ 初始化成功！系统已准备就绪。")
        print("🌐 请启动服务器并访问系统。")
    else:
        print("\n❌ 初始化失败！请检查错误信息。")
        sys.exit(1)