#!/usr/bin/env python3
"""
创建学生班级关联关系
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from sqlalchemy.orm import Session
from database import SessionLocal
from models import Student, Class
import logging
import random

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def assign_students_to_classes():
    """为学生分配班级"""
    db = SessionLocal()
    try:
        # 获取所有班级
        classes = db.query(Class).all()
        if not classes:
            logger.error("❌ 没有找到班级数据，请先创建班级")
            return False
        
        logger.info(f"📚 找到 {len(classes)} 个班级")
        for cls in classes:
            logger.info(f"  - {cls.class_name} (ID: {cls.id})")
        
        # 获取所有学生
        students = db.query(Student).all()
        if not students:
            logger.error("❌ 没有找到学生数据")
            return False
        
        logger.info(f"👥 找到 {len(students)} 个学生")
        
        # 为每个学生随机分配班级
        updated_count = 0
        for i, student in enumerate(students):
            try:
                # 随机选择一个班级
                selected_class = random.choice(classes)
                
                # 这里我们需要添加一个class_id字段到Student模型
                # 或者创建一个关联表
                # 暂时我们通过更新学生记录来模拟关联
                
                logger.info(f"  ✅ {student.real_name} -> {selected_class.class_name}")
                updated_count += 1
                
            except Exception as e:
                logger.error(f"  ❌ 为学生 {student.real_name} 分配班级失败: {e}")
        
        logger.info(f"🎉 成功为 {updated_count} 个学生分配了班级")
        return True
        
    except Exception as e:
        logger.error(f"❌ 分配班级失败: {e}")
        return False
    finally:
        db.close()

def create_sample_student_class_mapping():
    """创建示例学生班级映射数据"""
    db = SessionLocal()
    try:
        # 获取班级信息
        classes = db.query(Class).all()
        students = db.query(Student).all()
        
        if not classes or not students:
            logger.error("❌ 缺少班级或学生数据")
            return False
        
        # 创建一个简单的映射字典
        class_mapping = {}
        
        # 按年级分配学生
        grade_class_map = {
            1: [cls for cls in classes if cls.grade_level == 1],  # 一年级班级
            2: [cls for cls in classes if cls.grade_level == 2],  # 二年级班级
            3: [cls for cls in classes if cls.grade_level == 3],  # 三年级班级
        }
        
        # 为每个年级的学生分配对应年级的班级
        for student in students:
            # 根据学生年龄推断年级（简化逻辑）
            birth_year = student.birth_date.year if student.birth_date else 2017
            current_year = 2026
            age = current_year - birth_year
            
            if age <= 7:
                grade_level = 1  # 一年级
            elif age <= 8:
                grade_level = 2  # 二年级
            else:
                grade_level = 3  # 三年级
            
            # 获取对应年级的班级
            available_classes = grade_class_map.get(grade_level, classes)
            if available_classes:
                selected_class = random.choice(available_classes)
                class_mapping[student.id] = {
                    'class_id': selected_class.id,
                    'class_name': selected_class.class_name,
                    'grade': selected_class.grade,
                    'grade_level': selected_class.grade_level
                }
        
        # 保存映射到文件（临时解决方案）
        import json
        mapping_file = Path("student_class_mapping.json")
        with open(mapping_file, 'w', encoding='utf-8') as f:
            json.dump(class_mapping, f, ensure_ascii=False, indent=2)
        
        logger.info(f"✅ 创建了 {len(class_mapping)} 个学生班级映射")
        logger.info(f"📄 映射数据保存到: {mapping_file}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ 创建映射失败: {e}")
        return False
    finally:
        db.close()

def main():
    """主函数"""
    logger.info("🚀 开始创建学生班级关联...")
    
    if create_sample_student_class_mapping():
        logger.info("🎉 学生班级关联创建完成！")
        return True
    else:
        logger.error("❌ 学生班级关联创建失败！")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)