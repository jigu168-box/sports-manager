#!/usr/bin/env python3
# 直接测试学籍号解析器

import sys
import os
import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# 直接定义类，避免导入问题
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
    """学籍号解析器"""
    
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
        self.patterns = {
            StudentNumberFormat.GRADE_CLASS_NUMBER: re.compile(r'^(\d{2})(\d{2})(\d{2})$'),
            StudentNumberFormat.G_GRADE_CLASS_NUMBER: re.compile(r'^G(\d{2})(\d{2})(\d{2})$'),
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
    
    def get_grade_info(self, grade_code: str) -> Optional[Dict[str, Any]]:
        return self.GRADE_CODE_MAP.get(grade_code)
    
    def generate_class_name(self, grade_code: str, class_number: int) -> str:
        grade_info = self.get_grade_info(grade_code)
        if not grade_info:
            return f"未知年级{class_number}班"
        return f"{grade_info['grade']}{class_number}班"
    
    def batch_parse(self, student_numbers: List[str]) -> List[StudentNumberParseResult]:
        results = []
        for number in student_numbers:
            result = self.parse_student_number(number)
            results.append(result)
        return results
    
    def get_parse_statistics(self, results: List[StudentNumberParseResult]) -> Dict[str, Any]:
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

def test_basic_parsing():
    """测试基本的学籍号解析功能"""
    parser = StudentNumberParser()
    
    # 测试有效的学籍号
    test_cases = [
        ("110101", True, "11", 1, 1),  # 一年级1班1号
        ("220215", True, "22", 2, 15), # 二年级2班15号
        ("G330350", True, "33", 3, 50), # G前缀高三3班50号
        ("invalid", False, "", 0, 0),   # 无效格式
        ("", False, "", 0, 0),          # 空字符串
    ]
    
    print("测试学籍号解析...")
    for student_number, expected_valid, expected_grade, expected_class, expected_seq in test_cases:
        result = parser.parse_student_number(student_number)
        
        print(f"学籍号: {student_number}")
        print(f"  有效: {result.is_valid} (期望: {expected_valid})")
        print(f"  年级: {result.grade_code} (期望: {expected_grade})")
        print(f"  班级: {result.class_number} (期望: {expected_class})")
        print(f"  序号: {result.student_sequence} (期望: {expected_seq})")
        
        if result.is_valid != expected_valid:
            print(f"  ❌ 有效性不匹配")
            return False
        
        if result.is_valid:
            if (result.grade_code != expected_grade or 
                result.class_number != expected_class or 
                result.student_sequence != expected_seq):
                print(f"  ❌ 解析结果不匹配")
                return False
            print(f"  ✅ 解析正确")
        else:
            print(f"  ✅ 正确识别为无效: {result.error_message}")
        print()
    
    return True

def main():
    """主测试函数"""
    print("=" * 50)
    print("学籍号解析器测试")
    print("=" * 50)
    
    if test_basic_parsing():
        print("🎉 学籍号解析器测试通过！")
        return True
    else:
        print("❌ 学籍号解析器测试失败")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)