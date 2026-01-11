#!/usr/bin/env python3
# 修正后的导入服务 - 支持V1编码规则

import re
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StudentNumberFormat(Enum):
    GRADE_CLASS_NUMBER = "grade_class_number"  # 6位格式: [年级2位][班级2位][序号2位]
    G_GRADE_CLASS_NUMBER = "g_grade_class_number"  # G前缀6位格式
    V1_CLASS_CODE = "v1_class_code"  # 5位V1格式: [年级2位][校区2位][班级1位]
    FULL_FORMAT = "full_format"  # 完整格式
    UNKNOWN = "unknown"

@dataclass
class StudentNumberParseResult:
    original_number: str
    format_type: StudentNumberFormat
    grade_code: str
    class_number: int
    student_sequence: int
    is_valid: bool
    error_message: Optional[str] = None
    # 新增字段支持V1编码
    campus_code: Optional[str] = None
    campus_name: Optional[str] = None

@dataclass
class ImportResult:
    total_students: int
    imported_students: int
    created_classes: int
    updated_classes: int
    errors: List[str]
    warnings: List[str]
    success: bool
    parse_results: List[StudentNumberParseResult]
    
    def get_summary(self) -> str:
        if self.success:
            return f"导入成功: {self.imported_students}/{self.total_students} 学生, 创建 {self.created_classes} 个班级"
        else:
            return f"导入失败: {len(self.errors)} 个错误"

class StudentNumberParser:
    GRADE_CODE_MAP = {
        "11": {"grade": "一年级", "level": "小学", "numeric": 1},
        "12": {"grade": "二年级", "level": "小学", "numeric": 2},
        "13": {"grade": "三年级", "level": "小学", "numeric": 3},
        "14": {"grade": "四年级", "level": "小学", "numeric": 4},
        "15": {"grade": "五年级", "level": "小学", "numeric": 5},
        "16": {"grade": "六年级", "level": "小学", "numeric": 6},
        "21": {"grade": "七年级", "level": "初中", "numeric": 7},
        "22": {"grade": "八年级", "level": "初中", "numeric": 8},
        "23": {"grade": "九年级", "level": "初中", "numeric": 9},
        "31": {"grade": "高一", "level": "高中", "numeric": 10},
        "32": {"grade": "高二", "level": "高中", "numeric": 11},
        "33": {"grade": "高三", "level": "高中", "numeric": 12},
    }
    
    # V1校区代码映射
    CAMPUS_CODE_MAP = {
        "01": {"campus": "主校区", "name": "主校区"},
        "02": {"campus": "分校区", "name": "分校区"},
        "03": {"campus": "新校区", "name": "新校区"},
    }
    
    def __init__(self):
        self.patterns = {
            # V1 5位格式: [年级2位][校区2位][班级1位] - 优先匹配
            StudentNumberFormat.V1_CLASS_CODE: re.compile(r'^(\d{2})(\d{2})(\d{1})$'),
            # 标准6位格式: [年级2位][班级2位][序号2位]
            StudentNumberFormat.GRADE_CLASS_NUMBER: re.compile(r'^(\d{2})(\d{2})(\d{2})$'),
            # G前缀6位格式
            StudentNumberFormat.G_GRADE_CLASS_NUMBER: re.compile(r'^G(\d{2})(\d{2})(\d{2})$'),
        }
    
    def parse_student_number(self, student_number: str) -> StudentNumberParseResult:
        if not student_number or not isinstance(student_number, str):
            return StudentNumberParseResult(
                original_number=str(student_number),
                format_type=StudentNumberFormat.UNKNOWN,
                grade_code="", class_number=0, student_sequence=0,
                is_valid=False, error_message="学籍号为空或格式无效"
            )
        
        clean_number = student_number.strip().upper()
        
        # 按优先级尝试各种格式
        for format_type, pattern in self.patterns.items():
            match = pattern.match(clean_number)
            if match:
                try:
                    return self._parse_matched_groups(clean_number, format_type, match.groups())
                except Exception as e:
                    continue
        
        return StudentNumberParseResult(
            original_number=student_number, format_type=StudentNumberFormat.UNKNOWN,
            grade_code="", class_number=0, student_sequence=0,
            is_valid=False, error_message=f"无法识别的学籍号格式: {student_number}"
        )
    
    def _parse_matched_groups(self, original_number: str, format_type: StudentNumberFormat, 
                            groups: Tuple[str, ...]) -> StudentNumberParseResult:
        
        if format_type == StudentNumberFormat.V1_CLASS_CODE:
            # V1格式: [年级2位][校区2位][班级1位]
            grade_code, campus_code, class_code = groups
            class_number = int(class_code)
            student_sequence = 0  # V1格式中没有学生序号
            
            # 验证年级代码
            if grade_code not in self.GRADE_CODE_MAP:
                return StudentNumberParseResult(
                    original_number=original_number, format_type=format_type,
                    grade_code=grade_code, class_number=class_number, student_sequence=student_sequence,
                    is_valid=False, error_message=f"无效的年级代码: {grade_code}"
                )
            
            # 验证校区代码
            if campus_code not in self.CAMPUS_CODE_MAP:
                return StudentNumberParseResult(
                    original_number=original_number, format_type=format_type,
                    grade_code=grade_code, class_number=class_number, student_sequence=student_sequence,
                    is_valid=False, error_message=f"无效的校区代码: {campus_code}"
                )
            
            # 验证班级号
            if not (1 <= class_number <= 9):
                return StudentNumberParseResult(
                    original_number=original_number, format_type=format_type,
                    grade_code=grade_code, class_number=class_number, student_sequence=student_sequence,
                    is_valid=False, error_message=f"V1格式班级号超出范围 (1-9): {class_number}"
                )
            
            campus_info = self.CAMPUS_CODE_MAP[campus_code]
            return StudentNumberParseResult(
                original_number=original_number, format_type=format_type,
                grade_code=grade_code, class_number=class_number, student_sequence=student_sequence,
                is_valid=True, campus_code=campus_code, campus_name=campus_info['campus']
            )
        
        else:
            # 标准格式: [年级2位][班级2位][序号2位] 或 G前缀
            grade_code, class_code, sequence_code = groups
            class_number = int(class_code)
            student_sequence = int(sequence_code)
            
            if grade_code not in self.GRADE_CODE_MAP:
                return StudentNumberParseResult(
                    original_number=original_number, format_type=format_type,
                    grade_code=grade_code, class_number=class_number, student_sequence=student_sequence,
                    is_valid=False, error_message=f"无效的年级代码: {grade_code}"
                )
            
            if not (1 <= class_number <= 99) or not (1 <= student_sequence <= 99):
                return StudentNumberParseResult(
                    original_number=original_number, format_type=format_type,
                    grade_code=grade_code, class_number=class_number, student_sequence=student_sequence,
                    is_valid=False, error_message="班级号或序号超出范围"
                )
            
            return StudentNumberParseResult(
                original_number=original_number, format_type=format_type,
                grade_code=grade_code, class_number=class_number, student_sequence=student_sequence,
                is_valid=True
            )
    
    def get_grade_info(self, grade_code: str) -> Optional[Dict[str, Any]]:
        return self.GRADE_CODE_MAP.get(grade_code)
    
    def get_campus_info(self, campus_code: str) -> Optional[Dict[str, Any]]:
        return self.CAMPUS_CODE_MAP.get(campus_code)
    
    def generate_class_name(self, grade_code: str, class_number: int, campus_code: str = None) -> str:
        """生成班级名称"""
        grade_info = self.get_grade_info(grade_code)
        
        if campus_code:
            # V1格式：包含校区信息
            campus_info = self.get_campus_info(campus_code)
            if grade_info and campus_info:
                return f"{grade_info['grade']}{campus_info['campus']}{class_number}班"
            else:
                return f"未知年级{campus_code}校区{class_number}班"
        else:
            # 标准格式：不包含校区信息
            if grade_info:
                return f"{grade_info['grade']}{class_number}班"
            else:
                return f"未知年级{class_number}班"
    
    def generate_short_class_name(self, campus_code: str, class_number: int) -> str:
        """生成短班级名称（用于表格显示）"""
        campus_info = self.get_campus_info(campus_code)
        if campus_info:
            return f"{campus_info['campus']}{class_number}班"
        else:
            return f"{campus_code}校区{class_number}班"
    
    def batch_parse(self, student_numbers: List[str]) -> List[StudentNumberParseResult]:
        return [self.parse_student_number(num) for num in student_numbers]

class ImportService:
    def __init__(self, database_manager):
        self.db_manager = database_manager
        self.parser = StudentNumberParser()
    
    def import_students_from_data(self, student_data: List[Dict[str, Any]]) -> ImportResult:
        if not student_data or not isinstance(student_data, list):
            return ImportResult(0, 0, 0, 0, ["数据无效"], [], False, [])
        
        student_numbers = []
        errors = []
        
        for i, data in enumerate(student_data):
            if not isinstance(data, dict):
                errors.append(f"第{i+1}行数据格式无效")
                continue
            
            student_number = data.get('学籍号', '') or data.get('班级', '')  # 支持班级编码作为学籍号
            if not student_number:
                errors.append(f"第{i+1}行缺少学籍号或班级编码")
                continue
            
            student_numbers.append(str(student_number))
        
        if not student_numbers:
            return ImportResult(len(student_data), 0, 0, 0, errors, [], False, [])
        
        parse_results = self.parser.batch_parse(student_numbers)
        valid_results = [r for r in parse_results if r.is_valid]
        invalid_results = [r for r in parse_results if not r.is_valid]
        
        for result in invalid_results:
            errors.append(f"学籍号解析失败: {result.original_number} - {result.error_message}")
        
        # 计算需要创建的班级数
        class_keys = set()
        for result in valid_results:
            if result.campus_code:
                # V1格式班级键
                class_key = f"{result.grade_code}_{result.campus_code}_{result.class_number}"
            else:
                # 标准格式班级键
                class_key = f"{result.grade_code}_{result.class_number:02d}"
            class_keys.add(class_key)
        
        created_classes = len(class_keys)
        imported_students = len(valid_results)
        success = imported_students > 0
        
        return ImportResult(
            len(student_data), imported_students, created_classes, 0,
            errors, [], success, parse_results
        )