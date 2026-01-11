#!/usr/bin/env python3
"""
班级自动导入工具
从学生数据中自动提取和创建班级信息
"""

import re
from typing import List, Dict, Set, Optional, Tuple
from sqlalchemy.orm import Session
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)

class ClassAutoImporter:
    """班级自动导入器"""
    
    def __init__(self, db: Session):
        self.db = db
        # 延迟导入避免循环依赖
        self._class_crud = None
    
    @property
    def class_crud(self):
        """延迟加载ClassCRUD"""
        if self._class_crud is None:
            from crud import class_crud
            self._class_crud = class_crud
        return self._class_crud
    
    def extract_class_info_from_students(self, students_data: List[Dict]) -> List[Dict]:
        """
        从学生数据中提取班级信息
        
        Args:
            students_data: 学生数据列表，每个学生包含年级和班级信息
            
        Returns:
            提取的班级信息列表
        """
        class_info_set = set()
        
        for student in students_data:
            # 从学生数据中提取年级和班级信息
            grade = self._extract_grade(student)
            class_name = self._extract_class_name(student)
            
            if grade and class_name:
                # 使用元组作为集合元素，确保唯一性
                class_info_set.add((grade, class_name))
        
        # 转换为字典列表
        class_info_list = []
        for grade, class_name in class_info_set:
            class_info_list.append({
                'grade': grade,
                'class_name': class_name,
                'grade_level': self._get_grade_level(grade),
                'academic_year': self._get_current_academic_year()
            })
        
        return class_info_list
    
    def _extract_grade(self, student: Dict) -> Optional[str]:
        """从学生数据中提取年级信息"""
        # 尝试从不同字段提取年级信息
        grade_fields = ['grade', '年级', 'class_grade', 'student_grade']
        
        for field in grade_fields:
            if field in student and student[field]:
                grade_value = str(student[field]).strip()
                # 如果是编码格式，转换为中文名称
                grade_value = self._convert_grade_code_to_name(grade_value)
                return grade_value
        
        # 如果没有直接的年级字段，尝试从班级名称中提取
        class_name = student.get('class_name') or student.get('班级')
        if class_name:
            # 使用正则表达式提取年级信息
            grade_match = re.search(r'(\d+)年级', str(class_name))
            if grade_match:
                grade_num = grade_match.group(1)
                grade_value = self._convert_grade_number_to_name(grade_num)
                return grade_value
        
        return None
    
    def _extract_class_name(self, student: Dict) -> Optional[str]:
        """从学生数据中提取班级名称"""
        class_fields = ['class_name', '班级', 'class', 'className']
        
        for field in class_fields:
            if field in student and student[field]:
                class_value = str(student[field]).strip()
                return class_value
        
        return None
    
    def _get_grade_level(self, grade: str) -> int:
        """根据年级获取学段级别"""
        if not grade:
            return 1
        
        # 提取年级数字
        grade_num_match = re.search(r'(\d+)', grade)
        if grade_num_match:
            grade_num = int(grade_num_match.group(1))
            
            if 1 <= grade_num <= 6:
                return 1  # 小学
            elif 7 <= grade_num <= 9:
                return 2  # 初中
            elif 10 <= grade_num <= 12:
                return 3  # 高中
        
        return 1  # 默认小学
    
    def _get_current_academic_year(self) -> str:
        """获取当前学年"""
        current_year = datetime.now().year
        return f"{current_year}-{current_year + 1}"
    
    def _convert_grade_code_to_name(self, grade_value: str) -> str:
        """将年级编码转换为中文名称"""
        # 年级编码映射
        grade_code_map = {
            "11": "一年级", "12": "二年级", "13": "三年级", 
            "14": "四年级", "15": "五年级", "16": "六年级",
            "21": "七年级", "22": "八年级", "23": "九年级",
            "31": "十年级", "32": "十一年级", "33": "十二年级"
        }
        
        # 如果是编码格式，转换为中文
        if grade_value in grade_code_map:
            return grade_code_map[grade_value]
        
        # 如果已经是中文格式，直接返回
        if any(x in grade_value for x in ["一年级", "二年级", "三年级", "四年级", "五年级", "六年级"]):
            return grade_value
        
        # 如果是数字格式，转换为中文
        if grade_value.isdigit():
            num = int(grade_value)
            if 1 <= num <= 6:
                return self._convert_grade_number_to_name(str(num))
        
        return grade_value
    
    def _convert_grade_number_to_name(self, grade_num: str) -> str:
        """将年级数字转换为中文名称"""
        number_map = {
            "1": "一年级", "2": "二年级", "3": "三年级",
            "4": "四年级", "5": "五年级", "6": "六年级",
            "7": "七年级", "8": "八年级", "9": "九年级",
            "10": "十年级", "11": "十一年级", "12": "十二年级"
        }
        return number_map.get(grade_num, f"{grade_num}年级")
    
    def auto_create_classes(self, students_data: List[Dict]) -> Dict:
        """
        自动创建班级
        
        Args:
            students_data: 学生数据列表
            
        Returns:
            创建结果统计
        """
        # 提取班级信息
        class_info_list = self.extract_class_info_from_students(students_data)
        
        created_classes = []
        existing_classes = []
        failed_classes = []
        
        for class_info in class_info_list:
            try:
                # 检查班级是否已存在
                existing_class = self._get_class_by_name(class_info['class_name'])
                
                if existing_class:
                    existing_classes.append({
                        'id': existing_class.id,
                        'grade': existing_class.grade,
                        'class_name': existing_class.class_name,
                        'status': 'existing'
                    })
                else:
                    # 创建新班级
                    from schemas import ClassCreate
                    
                    # 准备完整的班级创建数据
                    class_create_data = {
                        'class_name': class_info['class_name'],
                        'grade': class_info['grade'],
                        'grade_level': class_info['grade_level'],
                        'academic_year': class_info['academic_year'],
                        'class_teacher_name': '待分配',  # 默认班主任
                        'assistant_teacher_name': None,
                        'max_student_count': 60,
                        'start_date': date.today()
                    }
                    
                    class_create = ClassCreate(**class_create_data)
                    new_class = self.class_crud.create_class(self.db, class_create)
                    
                    created_classes.append({
                        'id': new_class.id,
                        'grade': new_class.grade,
                        'class_name': new_class.class_name,
                        'status': 'created'
                    })
                    
            except Exception as e:
                logger.error(f"创建班级失败: {class_info}, 错误: {str(e)}")
                failed_classes.append({
                    'class_info': class_info,
                    'error': str(e),
                    'status': 'failed'
                })
        
        return {
            'created': created_classes,
            'existing': existing_classes,
            'failed': failed_classes,
            'summary': {
                'total_processed': len(class_info_list),
                'created_count': len(created_classes),
                'existing_count': len(existing_classes),
                'failed_count': len(failed_classes)
            }
        }
    
    def _get_class_by_name(self, class_name: str):
        """根据班级名称获取班级"""
        from models import Class as ClassModel
        return self.db.query(ClassModel).filter(ClassModel.class_name == class_name).first()
    
    def process_student_import(self, students_data: List[Dict]) -> Dict:
        """
        处理学生导入时的班级自动创建
        
        Args:
            students_data: 学生数据列表
            
        Returns:
            班级导入结果
        """
        try:
            # 自动创建班级
            result = self.auto_create_classes(students_data)
            return result
            
        except Exception as e:
            logger.error(f"班级自动导入处理失败: {str(e)}")
            return {
                'created': [],
                'existing': [],
                'failed': [],
                'summary': {
                    'total_processed': 0,
                    'created_count': 0,
                    'existing_count': 0,
                    'failed_count': 0
                },
                'error': str(e)
            }