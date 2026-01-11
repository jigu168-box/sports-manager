#!/usr/bin/env python3
"""
简单测试V1编码解析
"""

import sys
sys.path.append('backend')

from import_service import StudentNumberParser, StudentNumberParseResult

def test_simple():
    parser = StudentNumberParser()
    
    # 测试创建结果对象
    result = StudentNumberParseResult(
        original_number="11011",
        format_type=parser.patterns,
        grade_code="11",
        class_number=1,
        student_sequence=0,
        is_valid=True,
        segment=1,
        grade_level=1,
        class_code_full="11011"
    )
    
    print(f"Result: {result}")
    print(f"Has segment: {hasattr(result, 'segment')}")
    print(f"Segment value: {result.segment}")

if __name__ == "__main__":
    test_simple()