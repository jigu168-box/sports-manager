#!/usr/bin/env python3
# 完整的导入服务测试

import re
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# 完整的导入服务实现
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

class ImportService:
    def __init__(self, database_manager):
        self.db_manager = database_manager
        self.parser = StudentNumberParser()
    
    def import_students_from_data(self, student_data: List[Dict[str, Any]]) -> ImportResult:
        errors = []
        warnings = []
        parse_results = []
        created_classes = 0
        imported_students = 0
        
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
        
        # 模拟学生导入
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
        class_map = {}
        
        # 收集需要创建的班级
        class_info_set = set()
        for result in results:
            class_key = f"{result.grade_code}_{result.class_number:02d}"
            class_info_set.add((result.grade_code, result.class_number, class_key))
        
        # 创建班级信息
        for grade_code, class_number, class_key in class_info_set:
            class_name = self.parser.generate_class_name(grade_code, class_number)
            grade_info = self.parser.get_grade_info(grade_code)
            
            class_info = {
                "class_name": class_name,
                "grade_code": grade_code,
                "grade_name": grade_info['grade'] if grade_info else f"年级{grade_code}",
                "class_number": class_number,
                "school_level": grade_info['level'] if grade_info else "未知",
                "academic_year": 2024,
            }
            
            class_map[class_key] = class_info
        
        return class_map

# 测试函数
def test_class_auto_creation():
    """测试班级自动创建功能"""
    print("测试班级自动创建功能...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    import_service = ImportService(db_manager)
    
    # 准备测试数据
    student_data = [
        {"学籍号": "110101", "姓名": "张三"},
        {"学籍号": "110102", "姓名": "李四"},
        {"学籍号": "110201", "姓名": "王五"},
        {"学籍号": "220101", "姓名": "赵六"},
        {"学籍号": "G330150", "姓名": "孙七"},
        {"学籍号": "invalid", "姓名": "无效学生"},
    ]
    
    result = import_service.import_students_from_data(student_data)
    
    print(f"导入结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  导入学生数: {result.imported_students}")
    print(f"  创建班级数: {result.created_classes}")
    print(f"  成功: {result.success}")
    print(f"  错误数: {len(result.errors)}")
    
    if result.errors:
        print("  错误信息:")
        for error in result.errors:
            print(f"    - {error}")
    
    # 验证解析结果
    valid_results = [r for r in result.parse_results if r.is_valid]
    print(f"\n有效学籍号解析结果:")
    for result_item in valid_results:
        print(f"  {result_item.original_number} -> {result_item.grade_code}年级{result_item.class_number}班")
    
    # 验证期望结果
    expected_students = 5  # 5个有效学籍号
    expected_classes = 4   # 应该创建4个班级: 11-01, 11-02, 22-01, 33-01
    
    success = True
    if result.imported_students != expected_students:
        print(f"❌ 导入学生数不匹配: 期望{expected_students}, 实际{result.imported_students}")
        success = False
    
    if result.created_classes != expected_classes:
        print(f"❌ 创建班级数不匹配: 期望{expected_classes}, 实际{result.created_classes}")
        success = False
    
    if success:
        print("✅ 班级自动创建功能测试通过")
    else:
        print("❌ 班级自动创建功能测试失败")
    
    return success

def test_duplicate_class_handling():
    """测试重复班级处理"""
    print("\n测试重复班级处理...")
    
    class MockDatabaseManager:
        pass
    
    db_manager = MockDatabaseManager()
    import_service = ImportService(db_manager)
    
    # 准备包含重复班级的测试数据
    student_data = [
        {"学籍号": "110101", "姓名": "张三"},
        {"学籍号": "110102", "姓名": "李四"},
        {"学籍号": "110103", "姓名": "王五"},  # 同一个班级的多个学生
        {"学籍号": "220101", "姓名": "赵六"},
        {"学籍号": "220102", "姓名": "孙七"},  # 同一个班级的多个学生
    ]
    
    result = import_service.import_students_from_data(student_data)
    
    print(f"重复班级测试结果:")
    print(f"  总学生数: {result.total_students}")
    print(f"  导入学生数: {result.imported_students}")
    print(f"  创建班级数: {result.created_classes}")
    
    # 应该只创建2个班级，即使有5个学生
    expected_classes = 2  # 11-01 和 22-01
    expected_students = 5
    
    success = True
    if result.created_classes != expected_classes:
        print(f"❌ 重复班级处理错误: 期望{expected_classes}个班级, 实际{result.created_classes}个")
        success = False
    
    if result.imported_students != expected_students:
        print(f"❌ 学生导入数错误: 期望{expected_students}, 实际{result.imported_students}")
        success = False
    
    if success:
        print("✅ 重复班级处理正确")
    else:
        print("❌ 重复班级处理错误")
    
    return success

def main():
    """主测试函数"""
    print("=" * 60)
    print("完整导入服务测试")
    print("=" * 60)
    
    tests = [
        test_class_auto_creation,
        test_duplicate_class_handling,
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
        print("-" * 40)
    
    print(f"\n测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有导入服务测试通过！")
        return True
    else:
        print("⚠️  部分测试失败，需要修复。")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)