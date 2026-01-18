#!/usr/bin/env python3
"""
创建示例班级数据
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from database import SessionLocal
from models import Class
from datetime import date
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_sample_classes():
    """创建示例班级数据"""
    db = SessionLocal()
    try:
        # 检查是否已有班级
        existing_count = db.query(Class).count()
        if existing_count > 0:
            logger.info(f"✅ 数据库中已有 {existing_count} 个班级，跳过创建")
            return True
        
        # 创建示例班级
        sample_classes = [
            {
                "class_name": "一年级1班",
                "class_code": "1011",
                "grade": "一年级",
                "grade_level": 1,
                "academic_year": "2025-2026",
                "class_teacher_name": "王老师",
                "assistant_teacher_name": "李老师",
                "max_student_count": 30,
                "current_student_count": 25,
                "school_id": 1,
                "status": "active",
                "start_date": date(2025, 9, 1)
            },
            {
                "class_name": "一年级2班",
                "class_code": "1012",
                "grade": "一年级",
                "grade_level": 1,
                "academic_year": "2025-2026",
                "class_teacher_name": "张老师",
                "assistant_teacher_name": "刘老师",
                "max_student_count": 30,
                "current_student_count": 28,
                "school_id": 1,
                "status": "active",
                "start_date": date(2025, 9, 1)
            },
            {
                "class_name": "二年级1班",
                "class_code": "1021",
                "grade": "二年级",
                "grade_level": 2,
                "academic_year": "2025-2026",
                "class_teacher_name": "陈老师",
                "assistant_teacher_name": "赵老师",
                "max_student_count": 30,
                "current_student_count": 26,
                "school_id": 1,
                "status": "active",
                "start_date": date(2025, 9, 1)
            },
            {
                "class_name": "三年级1班",
                "class_code": "1031",
                "grade": "三年级",
                "grade_level": 3,
                "academic_year": "2025-2026",
                "class_teacher_name": "孙老师",
                "assistant_teacher_name": "周老师",
                "max_student_count": 30,
                "current_student_count": 29,
                "school_id": 1,
                "status": "active",
                "start_date": date(2025, 9, 1)
            }
        ]
        
        # 添加班级到数据库
        for class_data in sample_classes:
            class_obj = Class(**class_data)
            db.add(class_obj)
        
        db.commit()
        logger.info(f"✅ 成功创建 {len(sample_classes)} 个示例班级")
        
        # 验证创建结果
        classes = db.query(Class).all()
        for class_obj in classes:
            logger.info(f"  📚 {class_obj.class_name} ({class_obj.class_code}) - {class_obj.class_teacher_name}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 创建示例班级失败: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def main():
    """主函数"""
    logger.info("🚀 开始创建示例班级数据...")
    
    if create_sample_classes():
        logger.info("🎉 示例班级数据创建完成！")
        return True
    else:
        logger.error("❌ 示例班级数据创建失败！")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)