# 导入服务 - V1编码修复版本
import re
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, date
from dataclasses import dataclass
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StudentNumberFormat(Enum):
    GRADE_CLASS_NUMBER = "grade_class_number"  # 6位格式: [年级2位][班级2位][序号2位]
    G_GRADE_CLASS_NUMBER = "g_grade_class_number"  # G前缀6位格式
    V1_CLASS_CODE = "v1_class_code"  # 5位V1格式: [学段1位][年级1位][分隔符0][校区1位][班级1位]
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
    # V1编码专用字段
    campus_code: Optional[str] = None
    campus_name: Optional[str] = None
    segment: Optional[int] = None  # 学段 (1=小学, 2=初中, 3=高中)
    grade_level: Optional[int] = None  # 年级 (1-6)
    class_code_full: Optional[str] = None  # 完整的5位班级编码

class StudentNumberParser:
    """V1编码学籍号解析器"""
    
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
    
    def generate_v1_class_name(self, segment: int, grade_level: int, campus_name: str, class_number: int) -> str:
        """Generate V1 class name
        
        Args:
            segment: School segment (1=primary, 2=middle, 3=high)
            grade_level: Grade level (1-6)
            campus_name: Campus name
            class_number: Class number
            
        Returns:
            str: V1 format class name (e.g. 一年级主校区1班)
        """
        # Generate class name: campus + class_number + 班
        # Grade info is displayed separately in grade_code and grade fields
        return f"{campus_name}{class_number}班"
    
    def get_grade_info(self, grade_code: str) -> Optional[Dict[str, Any]]:
        """获取年级信息"""
        return self.GRADE_CODE_MAP.get(grade_code)
    
    def generate_class_name(self, grade_code: str, class_number: int, campus_name: str = None) -> str:
        """生成班级名称
        
        Args:
            grade_code: 年级代码 (如: 11, 22)
            class_number: 班级序号 (如: 1, 2)
            campus_name: 校区名称 (V1编码专用)
            
        Returns:
            str: 班级名称
        """
        if campus_name:
            # V1编码格式: 校区+班级序号+班
            return f"{campus_name}{class_number}班"
        else:
            # 传统格式: 年级+班级序号+班
            grade_info = self.get_grade_info(grade_code)
            if not grade_info:
                return f"未知年级{class_number}班"
            return f"{grade_info['grade']}{class_number}班"
    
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
class ImportResult:
    """导入结果"""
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

class ImportService:
    """导入服务 - 处理学生数据导入和班级自动创建"""
    
    def __init__(self, database_manager):
        """初始化导入服务
        
        Args:
            database_manager: 数据库管理器实例
        """
        self.db_manager = database_manager
        self.parser = StudentNumberParser()
    
    def import_students_from_data(self, student_data: List[Dict[str, Any]]) -> ImportResult:
        """从学生数据列表导入
        
        Args:
            student_data: 学生数据列表，每个元素包含学生信息
            
        Returns:
            ImportResult: 导入结果
        """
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
        
        # 提取学籍号并解析
        student_numbers = []
        for i, data in enumerate(student_data):
            if not isinstance(data, dict):
                errors.append(f"第{i+1}行数据格式无效")
                continue
            
            student_number = data.get('学籍号') or data.get('student_number', '')
            if not student_number:
                errors.append(f"第{i+1}行缺少学籍号")
                continue
            
            student_numbers.append(str(student_number))
        
        if not student_numbers:
            return ImportResult(
                total_students=len(student_data),
                imported_students=0,
                created_classes=0,
                updated_classes=0,
                errors=errors,
                warnings=warnings,
                success=False,
                parse_results=[]
            )
        
        # 解析所有学籍号
        parse_results = self.parser.batch_parse(student_numbers)
        
        # 统计解析结果
        valid_results = [r for r in parse_results if r.is_valid]
        invalid_results = [r for r in parse_results if not r.is_valid]
        
        if invalid_results:
            for result in invalid_results:
                errors.append(f"学籍号解析失败: {result.original_number} - {result.error_message}")
        
        # 如果没有有效的学籍号，直接返回
        if not valid_results:
            return ImportResult(
                total_students=len(student_data),
                imported_students=0,
                created_classes=0,
                updated_classes=0,
                errors=errors,
                warnings=warnings,
                success=False,
                parse_results=parse_results
            )
        
        # 创建班级映射
        class_map = self._create_classes_from_parse_results(valid_results)
        created_classes = len(class_map)
        
        # 模拟学生导入（实际实现需要数据库操作）
        imported_students = len(valid_results)
        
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
    
    def _create_classes_from_parse_results(self, results: List[StudentNumberParseResult]) -> Dict[str, Dict[str, Any]]:
        """根据解析结果创建班级映射
        
        Args:
            results: 有效的解析结果列表
            
        Returns:
            Dict[str, Dict]: 班级映射 {class_key: class_info}
        """
        class_map = {}
        
        # 收集需要创建的班级
        class_info_set = set()
        for result in results:
            if result.format_type == StudentNumberFormat.V1_CLASS_CODE:
                # V1编码格式
                class_key = result.class_code_full  # 使用完整的5位编码作为键
                class_info_set.add((
                    result.grade_code, 
                    result.class_number, 
                    class_key, 
                    result.campus_name,
                    result.segment,
                    result.grade_level,
                    "v1"
                ))
            else:
                # 传统格式
                class_key = f"{result.grade_code}_{result.class_number:02d}"
                class_info_set.add((
                    result.grade_code, 
                    result.class_number, 
                    class_key, 
                    None,
                    None,
                    None,
                    "traditional"
                ))
        
        # 创建班级信息
        for grade_code, class_number, class_key, campus_name, segment, grade_level, format_type in class_info_set:
            if format_type == "v1":
                # V1编码班级信息
                class_name = self.parser.generate_v1_class_name(segment, grade_level, campus_name, class_number)
                segment_info = self.parser.SEGMENT_MAP[segment]
                grade_name = segment_info["grades"][grade_level]
                school_level = segment_info["name"]
                
                class_info = {
                    "class_name": class_name,  # 主校区1班 (班级名称)
                    "grade_code": grade_code,  # 11 (年级编号)
                    "class_code": class_key,   # 11011 (班级编号)
                    "grade_name": grade_name,  # 一年级
                    "class_number": class_number,  # 1
                    "school_level": school_level,  # 小学
                    "campus_name": campus_name,    # 主校区
                    "academic_year": 2024,
                    "format_type": "v1"
                }
            else:
                # 传统格式班级信息
                class_name = self.parser.generate_class_name(grade_code, class_number)
                grade_info = self.parser.get_grade_info(grade_code)
                
                class_info = {
                    "class_name": class_name,
                    "grade_code": grade_code,
                    "class_code": class_key,
                    "grade_name": grade_info['grade'] if grade_info else f"年级{grade_code}",
                    "class_number": class_number,
                    "school_level": grade_info['level'] if grade_info else "未知",
                    "academic_year": 2024,
                    "format_type": "traditional"
                }
            
            class_map[class_key] = class_info
        
        return class_map
    
    def get_class_key(self, grade_code: str, class_number: int) -> str:
        """生成班级键
        
        Args:
            grade_code: 年级代码
            class_number: 班级号
            
        Returns:
            str: 班级键
        """
        return f"{grade_code}_{class_number:02d}"