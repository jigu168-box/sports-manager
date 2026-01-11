#!/usr/bin/env python3
# 测试当前学籍号解析逻辑

# 直接包含解析器代码
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class StudentNumberFormat(Enum):
    GRADE_CLASS_NUMBER = "grade_class_number"
    G_GRADE_CLASS_NUMBER = "g_grade_class_number"
    FULL_FORMAT = "full_format"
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

class StudentNumberParser:
    GRADE_CODE_MAP = {
        "11": {"grade": "一年级", "level": "小学", "numeric": 1},
        "12": {"grade": "二年级", "level": "小学", "numeric": 2},
        "21": {"grade": "七年级", "level": "初中", "numeric": 7},
        "22": {"grade": "八年级", "level": "初中", "numeric": 8},
        "31": {"grade": "高一", "level": "高中", "numeric": 10},
        "32": {"grade": "高二", "level": "高中", "numeric": 11},
    }
    
    def __init__(self):
        self.patterns = {
            StudentNumberFormat.GRADE_CLASS_NUMBER: re.compile(r'^(\d{2})(\d{2})(\d{2})$'),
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
        
        for format_type, pattern in self.patterns.items():
            match = pattern.match(clean_number)
            if match:
                try:
                    return self._parse_matched_groups(clean_number, format_type, match.groups())
                except:
                    continue
        
        return StudentNumberParseResult(
            original_number=student_number, format_type=StudentNumberFormat.UNKNOWN,
            grade_code="", class_number=0, student_sequence=0,
            is_valid=False, error_message=f"无法识别的学籍号格式: {student_number}"
        )
    
    def _parse_matched_groups(self, original_number: str, format_type: StudentNumberFormat, 
                            groups: Tuple[str, ...]) -> StudentNumberParseResult:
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

def test_specific_cases():
    """测试具体的学籍号案例"""
    parser = StudentNumberParser()
    
    test_cases = [
        "11011",   # 你提到的案例
        "110101",  # 当前实现支持的格式
        "110111",  # 另一个测试
    ]
    
    print("测试当前学籍号解析逻辑:")
    print("=" * 50)
    
    for student_number in test_cases:
        result = parser.parse_student_number(student_number)
        
        print(f"\n学籍号: {student_number}")
        print(f"  有效: {result.is_valid}")
        
        if result.is_valid:
            print(f"  年级代码: {result.grade_code}")
            print(f"  班级号: {result.class_number}")
            print(f"  学生序号: {result.student_sequence}")
            print(f"  格式类型: {result.format_type.value}")
        else:
            print(f"  错误: {result.error_message}")
    
    print("\n" + "=" * 50)
    print("分析:")
    print("当前实现使用 [年级2位][班级2位][序号2位] 格式")
    print("- 110101 -> 11年级 01班 01号 ✓")
    print("- 11011 -> 无法解析 (只有5位数字) ❌")
    print("\n如果需要支持 [年级1位][校区1位][班级2位][序号1位] 格式:")
    print("- 11011 -> 1年级 1校区 01班 1号")
    print("需要修改解析逻辑!")

if __name__ == "__main__":
    test_specific_cases()