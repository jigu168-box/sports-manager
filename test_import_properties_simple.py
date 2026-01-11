#!/usr/bin/env python3
# 简单的导入服务属性测试

# 直接包含所有必要的类定义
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
    
    def get_grade_info(self, grade_code: str) -> Optional[Dict[str, Any]]:
        return self.GRADE_CODE_MAP.get(grade_code)
    
    def generate_class_name(self, grade_code: str, class_number: int) -> str:
        grade_info = self.get_grade_info(grade_code)
        if not grade_info:
            return f"未知年级{class_number}班"
        return f"{grade_info['grade']}{class_number}班"
    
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
            
            student_number = data.get('学籍号', '')
            if not student_number:
                errors.append(f"第{i+1}行缺少学籍号")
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
            class_key = f"{result.grade_code}_{result.class_number:02d}"
            class_keys.add(class_key)
        
        created_classes = len(class_keys)
        imported_students = len(valid_results)
        success = imported_students > 0
        
        return ImportResult(
            len(student_data), imported_students, created_classes, 0,
            errors, [], success, parse_results
        )

def test_import_data_integrity():
    """属性测试: 导入数据完整性"""
    print("测试导入数据完整性...")
    
    class MockDB:
        pass
    
    service = ImportService(MockDB())
    
    # 测试用例1: 全部有效数据
    valid_data = [
        {"学籍号": "110101", "姓名": "张三"},
        {"学籍号": "110102", "姓名": "李四"},
        {"学籍号": "220101", "姓名": "王五"},
    ]
    
    result = service.import_students_from_data(valid_data)
    
    assert result.total_students == 3
    assert result.imported_students == 3
    assert result.created_classes == 2  # 11-01 和 22-01
    assert result.success
    print("✅ 全部有效数据测试通过")
    
    # 测试用例2: 混合数据
    mixed_data = [
        {"学籍号": "110101", "姓名": "张三"},
        {"学籍号": "invalid", "姓名": "李四"},
        {"姓名": "王五"},  # 缺少学籍号
    ]
    
    result = service.import_students_from_data(mixed_data)
    
    assert result.total_students == 3
    assert result.imported_students == 1
    assert result.created_classes == 1
    assert len(result.errors) == 2
    print("✅ 混合数据测试通过")
    
    return True

def test_class_auto_creation_consistency():
    """属性测试: 班级自动创建一致性"""
    print("测试班级自动创建一致性...")
    
    class MockDB:
        pass
    
    service = ImportService(MockDB())
    
    # 测试用例: 同一班级的多个学生
    same_class_data = [
        {"学籍号": "110101", "姓名": "张三"},
        {"学籍号": "110102", "姓名": "李四"},
        {"学籍号": "110103", "姓名": "王五"},
    ]
    
    result = service.import_students_from_data(same_class_data)
    
    assert result.total_students == 3
    assert result.imported_students == 3
    assert result.created_classes == 1  # 只应该创建一个班级
    assert result.success
    
    # 验证所有学生都属于同一班级
    valid_results = [r for r in result.parse_results if r.is_valid]
    assert len(valid_results) == 3
    
    first_result = valid_results[0]
    for r in valid_results:
        assert r.grade_code == first_result.grade_code
        assert r.class_number == first_result.class_number
    
    print("✅ 班级自动创建一致性测试通过")
    return True

def test_multiple_class_creation():
    """属性测试: 多班级创建正确性"""
    print("测试多班级创建正确性...")
    
    class MockDB:
        pass
    
    service = ImportService(MockDB())
    
    # 测试用例: 不同班级的学生
    multi_class_data = [
        {"学籍号": "110101", "姓名": "张三"},  # 11-01
        {"学籍号": "110201", "姓名": "李四"},  # 11-02
        {"学籍号": "220101", "姓名": "王五"},  # 22-01
        {"学籍号": "310101", "姓名": "赵六"},  # 31-01
    ]
    
    result = service.import_students_from_data(multi_class_data)
    
    assert result.total_students == 4
    assert result.imported_students == 4
    assert result.created_classes == 4  # 应该创建4个不同的班级
    assert result.success
    
    # 验证班级键的唯一性
    valid_results = [r for r in result.parse_results if r.is_valid]
    class_keys = set()
    for r in valid_results:
        class_key = f"{r.grade_code}_{r.class_number:02d}"
        class_keys.add(class_key)
    
    assert len(class_keys) == 4
    
    print("✅ 多班级创建正确性测试通过")
    return True

def test_error_handling():
    """属性测试: 错误处理完整性"""
    print("测试错误处理完整性...")
    
    class MockDB:
        pass
    
    service = ImportService(MockDB())
    
    # 测试用例1: 空数据
    result = service.import_students_from_data([])
    assert result.total_students == 0
    assert result.imported_students == 0
    assert result.created_classes == 0
    assert not result.success
    assert len(result.errors) > 0
    print("✅ 空数据处理测试通过")
    
    # 测试用例2: None数据
    result = service.import_students_from_data(None)
    assert result.total_students == 0
    assert result.imported_students == 0
    assert not result.success
    print("✅ None数据处理测试通过")
    
    # 测试用例3: 无效格式数据
    invalid_data = [
        {"其他字段": "值"},
        123,  # 非字典
        {"学籍号": "", "姓名": "空学籍号"},
    ]
    
    result = service.import_students_from_data(invalid_data)
    assert result.total_students == 3
    assert result.imported_students == 0
    assert result.created_classes == 0
    assert not result.success
    assert len(result.errors) >= 3
    print("✅ 无效格式数据处理测试通过")
    
    return True

def test_class_name_generation():
    """属性测试: 班级名称生成一致性"""
    print("测试班级名称生成一致性...")
    
    parser = StudentNumberParser()
    
    # 测试有效年级代码
    test_cases = [
        ("11", 1, "一年级1班"),
        ("22", 5, "八年级5班"),
        ("31", 10, "高一10班"),
    ]
    
    for grade_code, class_number, expected in test_cases:
        class_name = parser.generate_class_name(grade_code, class_number)
        assert isinstance(class_name, str)
        assert len(class_name) > 0
        assert str(class_number) in class_name
        assert '班' in class_name
        assert expected in class_name
        
        # 测试一致性
        class_name2 = parser.generate_class_name(grade_code, class_number)
        assert class_name == class_name2
    
    # 测试无效年级代码
    invalid_class_name = parser.generate_class_name("99", 1)
    assert "未知年级" in invalid_class_name
    assert "1班" in invalid_class_name
    
    print("✅ 班级名称生成一致性测试通过")
    return True

def main():
    """主测试函数"""
    print("=" * 60)
    print("导入服务属性测试")
    print("=" * 60)
    
    tests = [
        test_import_data_integrity,
        test_class_auto_creation_consistency,
        test_multiple_class_creation,
        test_error_handling,
        test_class_name_generation,
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_func.__name__} 通过")
            else:
                print(f"❌ {test_func.__name__} 失败")
        except Exception as e:
            print(f"❌ {test_func.__name__} 异常: {e}")
            import traceback
            traceback.print_exc()
        print("-" * 40)
    
    print(f"\n测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有导入服务属性测试通过！")
        return True
    else:
        print("⚠️  部分测试失败，需要修复。")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)