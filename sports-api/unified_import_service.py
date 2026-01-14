#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一导入服务 - 职责分离版本
学籍号负责个人信息，班级编号负责班级信息
整合了import_service.py中的多格式支持功能
"""

import re
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date
from dataclasses import dataclass
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 从import_service.py整合的枚举和数据类
class StudentNumberFormat(Enum):
    """学籍号格式枚举"""
    GRADE_CLASS_NUMBER = "grade_class_number"  # 6位格式: [年级2位][班级2位][序号2位]
    G_GRADE_CLASS_NUMBER = "g_grade_class_number"  # G前缀6位格式
    V1_CLASS_CODE = "v1_class_code"  # 5位V1格式: [学段1位][年级1位][分隔符0][校区1位][班级1位]
    FULL_FORMAT = "full_format"  # 完整格式
    UNKNOWN = "unknown"

@dataclass
class StudentNumberParseResult:
    """学籍号解析结果"""
    original_number: str
    format_type: StudentNumberFormat
    grade_code: str
    class_number: int
    student_sequence: int
    is_valid: bool
    error_message: Optional[str] = None
    # V1编码专用字段
    campus_code: Optional[str] = None
    campus_name: Optional[str] = None
    segment: Optional[int] = None  # 学段 (1=小学, 2=初中, 3=高中)
    grade_level: Optional[int] = None  # 年级 (1-6)
    class_code_full: Optional[str] = None  # 完整的5位班级编码

class ImportMode(Enum):
    """导入模式枚举"""
    INCREMENTAL = "incremental"  # 增量导入
    UPDATE = "update"  # 更新模式
    REPLACE = "replace"  # 覆盖模式

class StudentNumberParser:
    """V1编码学籍号解析器 - 整合自import_service.py"""
    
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
    
    # V1编码校区映射
    CAMPUS_CODE_MAP = {
        "1": "主校区",
        "2": "分校区", 
        "3": "新校区",
        "4": "东校区",
        "5": "西校区",
        "6": "南校区",
        "7": "北校区"
    }
    
    # V1编码学段映射
    SEGMENT_MAP = {
        1: {"name": "小学", "grades": {1: "一年级", 2: "二年级", 3: "三年级", 4: "四年级", 5: "五年级", 6: "六年级"}},
        2: {"name": "初中", "grades": {1: "七年级", 2: "八年级", 3: "九年级"}},
        3: {"name": "高中", "grades": {1: "高一", 2: "高二", 3: "高三"}}
    }
    
    def __init__(self):
        self.patterns = {
            StudentNumberFormat.GRADE_CLASS_NUMBER: re.compile(r'^(\d{2})(\d{2})(\d{2})$'),
            StudentNumberFormat.G_GRADE_CLASS_NUMBER: re.compile(r'^G(\d{2})(\d{2})(\d{2})$'),
            StudentNumberFormat.V1_CLASS_CODE: re.compile(r'^(\d)(\d)0(\d)(\d)$'),  # V1格式: X-X-0-X-X
            StudentNumberFormat.FULL_FORMAT: re.compile(r'^(\d{4,6})(\d{2})(\d{2})(\d{2})$'),
        }
    
    def parse_student_number(self, student_number: str) -> StudentNumberParseResult:
        """解析学籍号 - 支持多种格式"""
        if not student_number or not isinstance(student_number, str):
            return StudentNumberParseResult(
                original_number=str(student_number),
                format_type=StudentNumberFormat.UNKNOWN,
                grade_code="",
                class_number=0,
                student_sequence=0,
                is_valid=False,
                error_message="学籍号为空或格式无效"
            )
        
        clean_number = student_number.strip().upper()
        
        for format_type, pattern in self.patterns.items():
            match = pattern.match(clean_number)
            if match:
                try:
                    return self._parse_matched_groups(clean_number, format_type, match.groups())
                except Exception as e:
                    logger.warning(f"解析学籍号 {student_number} 时出错: {e}")
                    continue
        
        return StudentNumberParseResult(
            original_number=student_number,
            format_type=StudentNumberFormat.UNKNOWN,
            grade_code="",
            class_number=0,
            student_sequence=0,
            is_valid=False,
            error_message=f"无法识别的学籍号格式: {student_number}"
        )
    
    def _parse_matched_groups(self, original_number: str, format_type: StudentNumberFormat, 
                            groups: Tuple[str, ...]) -> StudentNumberParseResult:
        """解析匹配的分组"""
        
        # V1编码格式特殊处理
        if format_type == StudentNumberFormat.V1_CLASS_CODE:
            return self._parse_v1_class_code(original_number, groups)
        
        # 其他格式的处理
        if format_type == StudentNumberFormat.FULL_FORMAT:
            school_code, grade_code, class_code, sequence_code = groups
            class_number = int(class_code)
            student_sequence = int(sequence_code)
        else:
            grade_code, class_code, sequence_code = groups
            class_number = int(class_code)
            student_sequence = int(sequence_code)
        
        if grade_code not in self.GRADE_CODE_MAP:
            return StudentNumberParseResult(
                original_number=original_number,
                format_type=format_type,
                grade_code=grade_code,
                class_number=class_number,
                student_sequence=student_sequence,
                is_valid=False,
                error_message=f"无效的年级代码: {grade_code}"
            )
        
        if class_number < 1 or class_number > 99:
            return StudentNumberParseResult(
                original_number=original_number,
                format_type=format_type,
                grade_code=grade_code,
                class_number=class_number,
                student_sequence=student_sequence,
                is_valid=False,
                error_message=f"班级号超出合理范围 (1-99): {class_number}"
            )
        
        if student_sequence < 1 or student_sequence > 99:
            return StudentNumberParseResult(
                original_number=original_number,
                format_type=format_type,
                grade_code=grade_code,
                class_number=class_number,
                student_sequence=student_sequence,
                is_valid=False,
                error_message=f"学生序号超出合理范围 (1-99): {student_sequence}"
            )
        
        return StudentNumberParseResult(
            original_number=original_number,
            format_type=format_type,
            grade_code=grade_code,
            class_number=class_number,
            student_sequence=student_sequence,
            is_valid=True
        )
    
    def _parse_v1_class_code(self, original_number: str, groups: Tuple[str, ...]) -> StudentNumberParseResult:
        """解析V1格式的5位班级编码
        
        格式: X-X-0-X-X (学段-年级-分隔符-校区-班级)
        示例: 11011 -> 小学一年级主校区1班
        """
        segment_str, grade_str, campus_str, class_str = groups
        
        try:
            segment = int(segment_str)
            grade_level = int(grade_str)
            campus_code = campus_str
            class_number = int(class_str)
        except ValueError as e:
            return StudentNumberParseResult(
                original_number=original_number,
                format_type=StudentNumberFormat.V1_CLASS_CODE,
                grade_code="",
                class_number=0,
                student_sequence=0,
                is_valid=False,
                error_message=f"V1编码格式错误: {e}"
            )
        
        # 验证学段
        if segment not in self.SEGMENT_MAP:
            return StudentNumberParseResult(
                original_number=original_number,
                format_type=StudentNumberFormat.V1_CLASS_CODE,
                grade_code="",
                class_number=0,
                student_sequence=0,
                is_valid=False,
                error_message=f"无效的学段代码: {segment} (应为1-3)"
            )
        
        # 验证年级
        segment_info = self.SEGMENT_MAP[segment]
        if grade_level not in segment_info["grades"]:
            valid_grades = list(segment_info["grades"].keys())
            return StudentNumberParseResult(
                original_number=original_number,
                format_type=StudentNumberFormat.V1_CLASS_CODE,
                grade_code="",
                class_number=0,
                student_sequence=0,
                is_valid=False,
                error_message=f"无效的年级代码: {grade_level} (学段{segment}应为{valid_grades})"
            )
        
        # 验证校区
        if campus_code not in self.CAMPUS_CODE_MAP:
            return StudentNumberParseResult(
                original_number=original_number,
                format_type=StudentNumberFormat.V1_CLASS_CODE,
                grade_code="",
                class_number=0,
                student_sequence=0,
                is_valid=False,
                error_message=f"无效的校区代码: {campus_code}"
            )
        
        # 验证班级序号
        if class_number < 1 or class_number > 9:
            return StudentNumberParseResult(
                original_number=original_number,
                format_type=StudentNumberFormat.V1_CLASS_CODE,
                grade_code="",
                class_number=0,
                student_sequence=0,
                is_valid=False,
                error_message=f"班级序号超出范围 (1-9): {class_number}"
            )
        
        # 生成年级编号 (学段+年级)
        grade_code = f"{segment}{grade_level}"
        
        # 获取校区名称
        campus_name = self.CAMPUS_CODE_MAP[campus_code]
        
        return StudentNumberParseResult(
            original_number=original_number,
            format_type=StudentNumberFormat.V1_CLASS_CODE,
            grade_code=grade_code,
            class_number=class_number,
            student_sequence=0,  # V1编码中没有学生序号
            is_valid=True,
            campus_code=campus_code,
            campus_name=campus_name,
            segment=segment,
            grade_level=grade_level,
            class_code_full=original_number
        )
    
    def batch_parse(self, student_numbers: List[str]) -> List[StudentNumberParseResult]:
        """批量解析学籍号"""
        results = []
        for number in student_numbers:
            result = self.parse_student_number(number)
            results.append(result)
        return results
    
    def get_parse_statistics(self, results: List[StudentNumberParseResult]) -> Dict[str, Any]:
        """获取解析统计信息"""
        total = len(results)
        valid = sum(1 for r in results if r.is_valid)
        invalid = total - valid
        
        format_counts = {}
        for result in results:
            format_type = result.format_type.value
            format_counts[format_type] = format_counts.get(format_type, 0) + 1
        
        grade_counts = {}
        for result in results:
            if result.is_valid:
                grade_counts[result.grade_code] = grade_counts.get(result.grade_code, 0) + 1
        
        return {
            "total": total,
            "valid": valid,
            "invalid": invalid,
            "success_rate": valid / total if total > 0 else 0,
            "format_distribution": format_counts,
            "grade_distribution": grade_counts,
            "errors": [r.error_message for r in results if not r.is_valid and r.error_message]
        }
@dataclass
class PersonalInfo:
    """从学籍号提取的个人信息"""
    student_no: str
    id_card: str
    birth_date: str
    gender: str
    age: int
    province: str
    is_valid: bool
    error_message: Optional[str] = None

@dataclass
class ClassInfo:
    """从班级编号提取的班级信息"""
    class_code: str
    grade_code: str
    grade_name: str
    class_name: str
    school_level: str
    campus_name: str
    segment: int
    grade_level: int
    class_number: int
    is_valid: bool
    error_message: Optional[str] = None

@dataclass
class UnifiedImportResult:
    """统一导入结果"""
    personal_info: Optional[PersonalInfo]
    class_info: Optional[ClassInfo]
    is_valid: bool
    warnings: List[str]
    errors: List[str]

@dataclass
class ImportResult:
    """导入结果 - 兼容import_service.py"""
    total_students: int
    imported_students: int
    created_classes: int
    updated_classes: int
    errors: List[str]
    warnings: List[str]
    success: bool
    parse_results: List[StudentNumberParseResult]
    
    def get_summary(self) -> str:
        """获取导入结果摘要"""
        if self.success:
            return f"导入成功: {self.imported_students}/{self.total_students} 学生, 创建 {self.created_classes} 个班级"
        else:
            return f"导入失败: {len(self.errors)} 个错误"

class PersonalInfoExtractor:
    """个人信息提取器 - 专门处理学籍号"""
    
    # 省份代码映射（简化版）
    PROVINCE_MAP = {
        "11": "北京市", "12": "天津市", "13": "河北省", "14": "山西省",
        "15": "内蒙古", "21": "辽宁省", "22": "吉林省", "23": "黑龙江",
        "31": "上海市", "32": "江苏省", "33": "浙江省", "34": "安徽省",
        "35": "福建省", "36": "江西省", "37": "山东省", "41": "河南省",
        "42": "湖北省", "43": "湖南省", "44": "广东省", "45": "广西",
        "46": "海南省", "50": "重庆市", "51": "四川省", "52": "贵州省",
        "53": "云南省", "54": "西藏", "61": "陕西省", "62": "甘肃省",
        "63": "青海省", "64": "宁夏", "65": "新疆"
    }
    
    def __init__(self):
        self.parser = StudentNumberParser()
    
    def extract_from_student_no(self, student_no: str) -> PersonalInfo:
        """从学籍号提取个人信息"""
        
        # 格式验证
        if not student_no or not isinstance(student_no, str):
            return PersonalInfo(
                student_no=student_no,
                id_card="", birth_date="", gender="", age=0, province="",
                is_valid=False, error_message="学籍号为空"
            )
        
        student_no = student_no.strip().upper()
        
        # 检查G+身份证号格式
        if not student_no.startswith('G') or len(student_no) != 19:
            return PersonalInfo(
                student_no=student_no,
                id_card="", birth_date="", gender="", age=0, province="",
                is_valid=False, error_message="学籍号格式错误，应为G+18位身份证号"
            )
        
        try:
            # 提取身份证号
            id_card = student_no[1:]  # 去掉G
            
            # 提取出生日期
            birth_year = int(id_card[6:10])
            birth_month = int(id_card[10:12])
            birth_day = int(id_card[12:14])
            birth_date = f"{birth_year}-{birth_month:02d}-{birth_day:02d}"
            
            # 计算年龄
            today = date.today()
            age = today.year - birth_year
            if today.month < birth_month or (today.month == birth_month and today.day < birth_day):
                age -= 1
            
            # 判断性别
            gender_digit = int(id_card[16])
            gender = "男" if gender_digit % 2 == 1 else "女"
            
            # 提取省份
            province_code = id_card[:2]
            province = self.PROVINCE_MAP.get(province_code, "未知省份")
            
            return PersonalInfo(
                student_no=student_no,
                id_card=id_card,
                birth_date=birth_date,
                gender=gender,
                age=age,
                province=province,
                is_valid=True
            )
            
        except Exception as e:
            return PersonalInfo(
                student_no=student_no,
                id_card="", birth_date="", gender="", age=0, province="",
                is_valid=False, error_message=f"身份证号解析失败: {str(e)}"
            )
    
    def parse_student_number(self, student_number: str) -> StudentNumberParseResult:
        """兼容方法 - 调用内部parser"""
        return self.parser.parse_student_number(student_number)
        """从学籍号提取个人信息"""
        
        # 格式验证
        if not student_no or not isinstance(student_no, str):
            return PersonalInfo(
                student_no=student_no,
                id_card="", birth_date="", gender="", age=0, province="",
                is_valid=False, error_message="学籍号为空"
            )
        
        student_no = student_no.strip().upper()
        
        # 检查G+身份证号格式
        if not student_no.startswith('G') or len(student_no) != 19:
            return PersonalInfo(
                student_no=student_no,
                id_card="", birth_date="", gender="", age=0, province="",
                is_valid=False, error_message="学籍号格式错误，应为G+18位身份证号"
            )
        
        try:
            # 提取身份证号
            id_card = student_no[1:]  # 去掉G
            
            # 提取出生日期
            birth_year = int(id_card[6:10])
            birth_month = int(id_card[10:12])
            birth_day = int(id_card[12:14])
            birth_date = f"{birth_year}-{birth_month:02d}-{birth_day:02d}"
            
            # 计算年龄
            today = date.today()
            age = today.year - birth_year
            if today.month < birth_month or (today.month == birth_month and today.day < birth_day):
                age -= 1
            
            # 判断性别
            gender_digit = int(id_card[16])
            gender = "男" if gender_digit % 2 == 1 else "女"
            
            # 提取省份
            province_code = id_card[:2]
            province = self.PROVINCE_MAP.get(province_code, "未知省份")
            
            return PersonalInfo(
                student_no=student_no,
                id_card=id_card,
                birth_date=birth_date,
                gender=gender,
                age=age,
                province=province,
                is_valid=True
            )
            
        except Exception as e:
            return PersonalInfo(
                student_no=student_no,
                id_card="", birth_date="", gender="", age=0, province="",
                is_valid=False, error_message=f"身份证号解析失败: {str(e)}"
            )

class ClassInfoExtractor:
    """班级信息提取器 - 专门处理班级编号"""
    
    # 学段映射 - 与StudentNumberParser保持一致
    SEGMENT_MAP = {
        1: {
            "name": "小学",
            "grades": {
                1: "一年级", 2: "二年级", 3: "三年级",
                4: "四年级", 5: "五年级", 6: "六年级"
            }
        },
        2: {
            "name": "初中",
            "grades": {
                1: "七年级", 2: "八年级", 3: "九年级"
            }
        },
        3: {
            "name": "高中",
            "grades": {
                1: "高一", 2: "高二", 3: "高三"
            }
        }
    }
    
    # 校区映射 - 与StudentNumberParser保持一致
    CAMPUS_MAP = {
        "1": "主校区", "2": "分校区", "3": "新校区", "4": "东校区",
        "5": "西校区", "6": "南校区", "7": "北校区"
    }
    
    # 年级代码映射 - 与StudentNumberParser保持一致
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
    
    def __init__(self):
        self.parser = StudentNumberParser()
    
    def extract_from_class_code(self, class_code: str) -> ClassInfo:
        """从班级编号提取班级信息"""
        
        # 格式验证
        if not class_code or not isinstance(class_code, str):
            return ClassInfo(
                class_code=class_code,
                grade_code="", grade_name="", class_name="", school_level="",
                campus_name="", segment=0, grade_level=0, class_number=0,
                is_valid=False, error_message="班级编号为空"
            )
        
        class_code = class_code.strip()
        
        # 尝试解析V1编码格式
        if len(class_code) == 5 and re.match(r'^(\d)(\d)0(\d)(\d)$', class_code):
            return self._extract_from_v1_code(class_code)
        
        # 尝试解析标准格式 (年级编号+班级号)
        if len(class_code) >= 3:
            return self._extract_from_standard_code(class_code)
        
        return ClassInfo(
            class_code=class_code,
            grade_code="", grade_name="", class_name="", school_level="",
            campus_name="", segment=0, grade_level=0, class_number=0,
            is_valid=False, error_message="班级编号格式错误"
        )
    
    def _extract_from_v1_code(self, class_code: str) -> ClassInfo:
        """从V1编码提取班级信息"""
        # V1编码格式: XXYXZ (学段-年级-0-校区-班级)
        if len(class_code) != 5:
            return ClassInfo(
                class_code=class_code,
                grade_code="", grade_name="", class_name="", school_level="",
                campus_name="", segment=0, grade_level=0, class_number=0,
                is_valid=False, error_message="V1编码长度错误，应为5位"
            )
        
        try:
            # 直接按位置解析
            segment = int(class_code[0])
            grade_level = int(class_code[1])
            separator = int(class_code[2])  # 应该是0
            campus_code = class_code[3]
            class_number = int(class_code[4])
            
            # 验证分隔符
            if separator != 0:
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message="V1编码第3位必须为0"
                )
            
            # 验证学段
            if segment not in self.SEGMENT_MAP:
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message=f"无效的学段代码: {segment} (应为1-3)"
                )
            
            # 验证年级
            segment_info = self.SEGMENT_MAP[segment]
            if grade_level not in segment_info["grades"]:
                valid_grades = list(segment_info["grades"].keys())
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message=f"无效的年级级别: {grade_level} (学段{segment}应为{valid_grades})"
                )
            
            # 验证校区
            if campus_code not in self.CAMPUS_MAP:
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message=f"无效的校区代码: {campus_code}"
                )
            
            # 验证班级序号
            if class_number < 1 or class_number > 9:
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message=f"班级序号超出范围 (1-9): {class_number}"
                )
            
            # 生成信息
            grade_code = f"{segment}{grade_level}"
            grade_name = segment_info["grades"][grade_level]
            school_level = segment_info["name"]
            campus_name = self.CAMPUS_MAP[campus_code]
            class_name = f"{campus_name}{class_number}班"
            
            return ClassInfo(
                class_code=class_code,
                grade_code=grade_code,
                grade_name=grade_name,
                class_name=class_name,
                school_level=school_level,
                campus_name=campus_name,
                segment=segment,
                grade_level=grade_level,
                class_number=class_number,
                is_valid=True
            )
            
        except (ValueError, IndexError) as e:
            return ClassInfo(
                class_code=class_code,
                grade_code="", grade_name="", class_name="", school_level="",
                campus_name="", segment=0, grade_level=0, class_number=0,
                is_valid=False, error_message=f"V1编码解析失败: {str(e)}"
            )
    
    def _extract_from_standard_code(self, class_code: str) -> ClassInfo:
        """从标准格式提取班级信息"""
        try:
            # 尝试解析年级编号+班级号格式
            if len(class_code) >= 3:
                grade_code = class_code[:2]
                class_number = int(class_code[2:])
                
                if grade_code in self.GRADE_CODE_MAP:
                    grade_info = self.GRADE_CODE_MAP[grade_code]
                    
                    return ClassInfo(
                        class_code=class_code,
                        grade_code=grade_code,
                        grade_name=grade_info["grade"],
                        class_name=f"{grade_info['grade']}{class_number}班",
                        school_level=grade_info["level"],
                        campus_name="",
                        segment=0,
                        grade_level=0,
                        class_number=class_number,
                        is_valid=True
                    )
            
            return ClassInfo(
                class_code=class_code,
                grade_code="", grade_name="", class_name="", school_level="",
                campus_name="", segment=0, grade_level=0, class_number=0,
                is_valid=False, error_message=f"无法解析的班级编号格式: {class_code}"
            )
            
        except Exception as e:
            return ClassInfo(
                class_code=class_code,
                grade_code="", grade_name="", class_name="", school_level="",
                campus_name="", segment=0, grade_level=0, class_number=0,
                is_valid=False, error_message=f"标准格式解析失败: {str(e)}"
            )
        """从班级编号提取班级信息"""
        
        # 格式验证
        if not class_code or not isinstance(class_code, str):
            return ClassInfo(
                class_code=class_code,
                grade_code="", grade_name="", class_name="", school_level="",
                campus_name="", segment=0, grade_level=0, class_number=0,
                is_valid=False, error_message="班级编号为空"
            )
        
        class_code = class_code.strip()
        
        # 检查V1编码格式
        if not re.match(r'^(\d)(\d)0(\d)(\d)$', class_code):
            return ClassInfo(
                class_code=class_code,
                grade_code="", grade_name="", class_name="", school_level="",
                campus_name="", segment=0, grade_level=0, class_number=0,
                is_valid=False, error_message="班级编号格式错误，应为5位V1编码(X-X-0-X-X)"
            )
        
        try:
            # 解析各部分
            segment = int(class_code[0])
            grade_level = int(class_code[1])
            separator = int(class_code[2])  # 应该是0
            campus_code = class_code[3]
            class_number = int(class_code[4])
            
            # 验证分隔符
            if separator != 0:
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message="V1编码第3位必须为0"
                )
            
            # 验证学段
            if segment not in self.SEGMENT_MAP:
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message=f"无效的学段代码: {segment} (应为1-3)"
                )
            
            # 验证年级
            segment_info = self.SEGMENT_MAP[segment]
            if grade_level not in segment_info["grades"]:
                valid_grades = list(segment_info["grades"].keys())
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message=f"无效的年级级别: {grade_level} (学段{segment}应为{valid_grades})"
                )
            
            # 验证校区
            if campus_code not in self.CAMPUS_MAP:
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message=f"无效的校区代码: {campus_code}"
                )
            
            # 验证班级序号
            if class_number < 1 or class_number > 9:
                return ClassInfo(
                    class_code=class_code,
                    grade_code="", grade_name="", class_name="", school_level="",
                    campus_name="", segment=0, grade_level=0, class_number=0,
                    is_valid=False, error_message=f"班级序号超出范围 (1-9): {class_number}"
                )
            
            # 生成信息
            grade_code = f"{segment}{grade_level}"
            grade_name = segment_info["grades"][grade_level]
            school_level = segment_info["name"]
            campus_name = self.CAMPUS_MAP[campus_code]
            class_name = f"{campus_name}{class_number}班"
            
            return ClassInfo(
                class_code=class_code,
                grade_code=grade_code,
                grade_name=grade_name,
                class_name=class_name,
                school_level=school_level,
                campus_name=campus_name,
                segment=segment,
                grade_level=grade_level,
                class_number=class_number,
                is_valid=True
            )
            
        except Exception as e:
            return ClassInfo(
                class_code=class_code,
                grade_code="", grade_name="", class_name="", school_level="",
                campus_name="", segment=0, grade_level=0, class_number=0,
                is_valid=False, error_message=f"班级编号解析失败: {str(e)}"
            )

class UnifiedImportService:
    """统一导入服务 - 职责分离版本"""
    
    def __init__(self):
        self.personal_extractor = PersonalInfoExtractor()
        self.class_extractor = ClassInfoExtractor()
    
    def process_student_data(self, student_data: Dict[str, Any], 
                           mode: ImportMode = ImportMode.INCREMENTAL) -> UnifiedImportResult:
        """处理学生数据 - 统一逻辑"""
        
        warnings = []
        errors = []
        
        # 提取个人信息（从学籍号）
        personal_info = None
        if student_data.get('student_no') or student_data.get('学籍号'):
            student_no = student_data.get('student_no') or student_data.get('学籍号')
            personal_info = self.personal_extractor.extract_from_student_no(student_no)
            
            if not personal_info.is_valid:
                errors.append(f"个人信息提取失败: {personal_info.error_message}")
        
        # 提取班级信息（从班级编号）
        class_info = None
        if student_data.get('class_code') or student_data.get('班级编号'):
            class_code = student_data.get('class_code') or student_data.get('班级编号')
            class_info = self.class_extractor.extract_from_class_code(class_code)
            
            if not class_info.is_valid:
                errors.append(f"班级信息提取失败: {class_info.error_message}")
        
        # 检查必要信息
        if not personal_info and not class_info:
            errors.append("缺少学籍号或班级编号，无法处理")
        
        # 如果只有学籍号没有班级编号，给出建议
        if personal_info and personal_info.is_valid and not class_info:
            warnings.append("建议提供班级编号以获得完整的班级信息")
        
        # 如果只有班级编号没有学籍号，给出建议
        if class_info and class_info.is_valid and not personal_info:
            warnings.append("建议提供学籍号以获得完整的个人信息")
        
        return UnifiedImportResult(
            personal_info=personal_info,
            class_info=class_info,
            is_valid=len(errors) == 0,
            warnings=warnings,
            errors=errors
        )
    
    def generate_complete_student_data(self, result: UnifiedImportResult, 
                                     original_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成完整的学生数据"""
        
        complete_data = original_data.copy()
        
        # 填充个人信息
        if result.personal_info and result.personal_info.is_valid:
            complete_data.update({
                'student_no': result.personal_info.student_no,
                'id_card': result.personal_info.id_card,
                'birth_date': result.personal_info.birth_date,
                'gender': result.personal_info.gender,
                'age': result.personal_info.age,
                'province': result.personal_info.province
            })
        
        # 填充班级信息
        if result.class_info and result.class_info.is_valid:
            complete_data.update({
                'class_code': result.class_info.class_code,
                'grade_code': result.class_info.grade_code,
                'grade_name': result.class_info.grade_name,
                'class_name': result.class_info.class_name,
                'school_level': result.class_info.school_level,
                'campus_name': result.class_info.campus_name
            })
        
        return complete_data
    
    def batch_process(self, students_data: List[Dict[str, Any]], 
                     mode: ImportMode = ImportMode.INCREMENTAL) -> List[Dict[str, Any]]:
        """批量处理学生数据"""
        
        results = []
        
        for i, student_data in enumerate(students_data):
            try:
                # 处理单个学生
                result = self.process_student_data(student_data, mode)
                
                # 生成完整数据
                complete_data = self.generate_complete_student_data(result, student_data)
                
                # 添加处理状态
                complete_data['_processing_result'] = {
                    'is_valid': result.is_valid,
                    'warnings': result.warnings,
                    'errors': result.errors,
                    'row_number': i + 1
                }
                
                results.append(complete_data)
                
            except Exception as e:
                # 处理异常
                error_data = student_data.copy()
                error_data['_processing_result'] = {
                    'is_valid': False,
                    'warnings': [],
                    'errors': [f"处理异常: {str(e)}"],
                    'row_number': i + 1
                }
                results.append(error_data)
        
        return results
    
    # 兼容import_service.py的方法
    def import_students_from_data(self, student_data: List[Dict[str, Any]]) -> ImportResult:
        """兼容方法 - 从学生数据列表导入"""
        errors = []
        warnings = []
        parse_results = []
        created_classes = 0
        imported_students = 0
        
        # 验证数据格式
        if not student_data or not isinstance(student_data, list):
            return ImportResult(
                total_students=0,
                imported_students=0,
                created_classes=0,
                updated_classes=0,
                errors=["学生数据为空或格式无效"],
                warnings=[],
                success=False,
                parse_results=[]
            )
        
        # 处理每个学生数据
        for i, data in enumerate(student_data):
            if not isinstance(data, dict):
                errors.append(f"第{i+1}行数据格式无效")
                continue
            
            try:
                # 使用统一导入逻辑处理
                result = self.process_student_data(data)
                
                if result.is_valid:
                    imported_students += 1
                    
                    # 如果有班级信息，计算创建的班级数
                    if result.class_info and result.class_info.is_valid:
                        created_classes += 1
                else:
                    errors.extend(result.errors)
                
                warnings.extend(result.warnings)
                
                # 创建兼容的解析结果
                if result.personal_info or result.class_info:
                    parse_result = StudentNumberParseResult(
                        original_number=data.get('student_no', data.get('学籍号', '')),
                        format_type=StudentNumberFormat.UNKNOWN,
                        grade_code=result.class_info.grade_code if result.class_info else "",
                        class_number=result.class_info.class_number if result.class_info else 0,
                        student_sequence=0,
                        is_valid=result.is_valid
                    )
                    parse_results.append(parse_result)
                
            except Exception as e:
                errors.append(f"第{i+1}行处理异常: {str(e)}")
        
        success = len(errors) == 0 or imported_students > 0
        
        return ImportResult(
            total_students=len(student_data),
            imported_students=imported_students,
            created_classes=created_classes,
            updated_classes=0,
            errors=errors,
            warnings=warnings,
            success=success,
            parse_results=parse_results
        )
        """处理学生数据 - 统一逻辑"""
        
        warnings = []
        errors = []
        
        # 提取个人信息（从学籍号）
        personal_info = None
        if student_data.get('student_no') or student_data.get('学籍号'):
            student_no = student_data.get('student_no') or student_data.get('学籍号')
            personal_info = self.personal_extractor.extract_from_student_no(student_no)
            
            if not personal_info.is_valid:
                errors.append(f"个人信息提取失败: {personal_info.error_message}")
        
        # 提取班级信息（从班级编号）
        class_info = None
        if student_data.get('class_code') or student_data.get('班级编号'):
            class_code = student_data.get('class_code') or student_data.get('班级编号')
            class_info = self.class_extractor.extract_from_class_code(class_code)
            
            if not class_info.is_valid:
                errors.append(f"班级信息提取失败: {class_info.error_message}")
        
        # 检查必要信息
        if not personal_info and not class_info:
            errors.append("缺少学籍号或班级编号，无法处理")
        
        # 如果只有学籍号没有班级编号，给出建议
        if personal_info and personal_info.is_valid and not class_info:
            warnings.append("建议提供班级编号以获得完整的班级信息")
        
        # 如果只有班级编号没有学籍号，给出建议
        if class_info and class_info.is_valid and not personal_info:
            warnings.append("建议提供学籍号以获得完整的个人信息")
        
        return UnifiedImportResult(
            personal_info=personal_info,
            class_info=class_info,
            is_valid=len(errors) == 0,
            warnings=warnings,
            errors=errors
        )
    
    def generate_complete_student_data(self, result: UnifiedImportResult, 
                                     original_data: Dict[str, Any]) -> Dict[str, Any]:
        """生成完整的学生数据"""
        
        complete_data = original_data.copy()
        
        # 填充个人信息
        if result.personal_info and result.personal_info.is_valid:
            complete_data.update({
                'student_no': result.personal_info.student_no,
                'id_card': result.personal_info.id_card,
                'birth_date': result.personal_info.birth_date,
                'gender': result.personal_info.gender,
                'age': result.personal_info.age,
                'province': result.personal_info.province
            })
        
        # 填充班级信息
        if result.class_info and result.class_info.is_valid:
            complete_data.update({
                'class_code': result.class_info.class_code,
                'grade_code': result.class_info.grade_code,
                'grade_name': result.class_info.grade_name,
                'class_name': result.class_info.class_name,
                'school_level': result.class_info.school_level,
                'campus_name': result.class_info.campus_name
            })
        
        return complete_data
    
    def batch_process(self, students_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """批量处理学生数据"""
        
        results = []
        
        for i, student_data in enumerate(students_data):
            try:
                # 处理单个学生
                result = self.process_student_data(student_data)
                
                # 生成完整数据
                complete_data = self.generate_complete_student_data(result, student_data)
                
                # 添加处理状态
                complete_data['_processing_result'] = {
                    'is_valid': result.is_valid,
                    'warnings': result.warnings,
                    'errors': result.errors,
                    'row_number': i + 1
                }
                
                results.append(complete_data)
                
            except Exception as e:
                # 处理异常
                error_data = student_data.copy()
                error_data['_processing_result'] = {
                    'is_valid': False,
                    'warnings': [],
                    'errors': [f"处理异常: {str(e)}"],
                    'row_number': i + 1
                }
                results.append(error_data)
        
        return results

# 使用示例和测试
def test_unified_service():
    """测试统一导入服务"""
    
    service = UnifiedImportService()
    
    # 测试数据
    test_cases = [
        {
            "name": "张三",
            "student_no": "G110106201906103314",
            "class_code": "11011"
        },
        {
            "name": "李四", 
            "student_no": "G110106201807103315"
        },
        {
            "name": "王五",
            "class_code": "12011"
        },
        {
            "name": "赵六",
            "student_no": "G110106201906103314",
            "class_code": "21011"
        }
    ]
    
    print("🧪 测试统一导入服务")
    print("=" * 60)
    
    for i, test_data in enumerate(test_cases, 1):
        print(f"\n📋 测试案例 {i}: {test_data['name']}")
        print(f"输入: {test_data}")
        
        result = service.process_student_data(test_data)
        complete_data = service.generate_complete_student_data(result, test_data)
        
        print(f"✅ 处理结果: {'成功' if result.is_valid else '失败'}")
        
        if result.personal_info and result.personal_info.is_valid:
            print(f"👤 个人信息: 出生{result.personal_info.birth_date}, {result.personal_info.gender}, {result.personal_info.age}岁, {result.personal_info.province}")
        
        if result.class_info and result.class_info.is_valid:
            print(f"🏫 班级信息: {result.class_info.school_level}{result.class_info.grade_name}{result.class_info.class_name}")
        
        if result.warnings:
            print(f"⚠️  警告: {'; '.join(result.warnings)}")
        
        if result.errors:
            print(f"❌ 错误: {'; '.join(result.errors)}")

if __name__ == "__main__":
    test_unified_service()