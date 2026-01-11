#!/usr/bin/env python3
"""
班级学生人数管理工具
用于计算和更新班级的当前学生人数
"""

from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)

class ClassStudentCountManager:
    """班级学生人数管理器"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_class_student_count(self, class_id: int) -> int:
        """
        计算指定班级的当前学生人数
        
        Args:
            class_id: 班级ID
            
        Returns:
            当前学生人数
        """
        try:
            from models import StudentClassRelation, Student, StatusEnum
            
            # 通过学生班级关联表统计活跃学生数量
            count = self.db.query(func.count(StudentClassRelation.id)).join(
                Student, StudentClassRelation.student_id == Student.id
            ).filter(
                StudentClassRelation.class_id == class_id,
                Student.status == StatusEnum.active
            ).scalar()
            
            return count or 0
            
        except Exception as e:
            logger.error(f"计算班级 {class_id} 学生人数失败: {str(e)}")
            return 0
    
    def update_class_student_count(self, class_id: int) -> bool:
        """
        更新指定班级的学生人数
        
        Args:
            class_id: 班级ID
            
        Returns:
            是否更新成功
        """
        try:
            from models import Class as ClassModel
            
            # 计算当前学生人数
            current_count = self.calculate_class_student_count(class_id)
            
            # 更新班级记录
            class_obj = self.db.query(ClassModel).filter(ClassModel.id == class_id).first()
            if class_obj:
                class_obj.current_student_count = current_count
                self.db.commit()
                logger.info(f"更新班级 {class_id} 学生人数为 {current_count}")
                return True
            else:
                logger.warning(f"班级 {class_id} 不存在")
                return False
                
        except Exception as e:
            logger.error(f"更新班级 {class_id} 学生人数失败: {str(e)}")
            self.db.rollback()
            return False
    
    def update_all_classes_student_count(self) -> Dict[str, int]:
        """
        更新所有班级的学生人数
        
        Returns:
            更新结果统计
        """
        try:
            from models import Class as ClassModel, StatusEnum
            
            # 获取所有活跃班级
            classes = self.db.query(ClassModel).filter(
                ClassModel.status == StatusEnum.active
            ).all()
            
            updated_count = 0
            failed_count = 0
            
            for class_obj in classes:
                if self.update_class_student_count(class_obj.id):
                    updated_count += 1
                else:
                    failed_count += 1
            
            return {
                'total_classes': len(classes),
                'updated_count': updated_count,
                'failed_count': failed_count
            }
            
        except Exception as e:
            logger.error(f"批量更新班级学生人数失败: {str(e)}")
            return {
                'total_classes': 0,
                'updated_count': 0,
                'failed_count': 0,
                'error': str(e)
            }
    
    def get_class_student_count_info(self, class_id: int) -> Dict:
        """
        获取班级学生人数详细信息
        
        Args:
            class_id: 班级ID
            
        Returns:
            班级学生人数信息
        """
        try:
            from models import Class as ClassModel, StudentClassRelation, Student, StatusEnum
            
            class_obj = self.db.query(ClassModel).filter(ClassModel.id == class_id).first()
            if not class_obj:
                return {'error': '班级不存在'}
            
            # 计算实际学生人数
            actual_count = self.calculate_class_student_count(class_id)
            
            # 获取学生详细信息
            students = self.db.query(Student).join(
                StudentClassRelation, Student.id == StudentClassRelation.student_id
            ).filter(
                StudentClassRelation.class_id == class_id,
                Student.status == StatusEnum.active
            ).all()
            
            return {
                'class_id': class_id,
                'class_name': class_obj.class_name,
                'grade': class_obj.grade,
                'max_student_count': class_obj.max_student_count,
                'current_student_count': class_obj.current_student_count,
                'actual_student_count': actual_count,
                'is_count_accurate': class_obj.current_student_count == actual_count,
                'students': [
                    {
                        'id': student.id,
                        'name': student.real_name,
                        'student_no': student.student_no,
                        'gender': student.gender.value if student.gender else None
                    }
                    for student in students
                ]
            }
            
        except Exception as e:
            logger.error(f"获取班级 {class_id} 学生人数信息失败: {str(e)}")
            return {'error': str(e)}

def create_student_class_relation(db: Session, student_id: int, class_id: int, academic_year: str = None) -> bool:
    """
    创建学生班级关联关系
    
    Args:
        db: 数据库会话
        student_id: 学生ID
        class_id: 班级ID
        academic_year: 学年，默认为当前学年
        
    Returns:
        是否创建成功
    """
    try:
        from models import StudentClassRelation
        from datetime import datetime, date
        
        if not academic_year:
            current_year = datetime.now().year
            academic_year = f"{current_year}-{current_year + 1}"
        
        # 检查关联是否已存在
        existing_relation = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student_id,
            StudentClassRelation.class_id == class_id,
            StudentClassRelation.academic_year == academic_year
        ).first()
        
        if existing_relation:
            logger.info(f"学生 {student_id} 与班级 {class_id} 的关联已存在")
            return True
        
        # 创建新的关联关系
        relation = StudentClassRelation(
            student_id=student_id,
            class_id=class_id,
            academic_year=academic_year,
            join_date=date.today(),  # 添加加入日期
            is_current=True
        )
        
        db.add(relation)
        db.commit()
        
        # 更新班级学生人数
        manager = ClassStudentCountManager(db)
        manager.update_class_student_count(class_id)
        
        logger.info(f"成功创建学生 {student_id} 与班级 {class_id} 的关联")
        return True
        
    except Exception as e:
        logger.error(f"创建学生班级关联失败: {str(e)}")
        db.rollback()
        return False

def remove_student_class_relation(db: Session, student_id: int, class_id: int) -> bool:
    """
    移除学生班级关联关系
    
    Args:
        db: 数据库会话
        student_id: 学生ID
        class_id: 班级ID
        
    Returns:
        是否移除成功
    """
    try:
        from models import StudentClassRelation
        
        # 删除关联关系
        deleted_count = db.query(StudentClassRelation).filter(
            StudentClassRelation.student_id == student_id,
            StudentClassRelation.class_id == class_id
        ).delete()
        
        db.commit()
        
        if deleted_count > 0:
            # 更新班级学生人数
            manager = ClassStudentCountManager(db)
            manager.update_class_student_count(class_id)
            
            logger.info(f"成功移除学生 {student_id} 与班级 {class_id} 的关联")
            return True
        else:
            logger.warning(f"学生 {student_id} 与班级 {class_id} 的关联不存在")
            return False
        
    except Exception as e:
        logger.error(f"移除学生班级关联失败: {str(e)}")
        db.rollback()
        return False