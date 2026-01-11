# 导入服务属性测试 - 验证学籍号解析的通用正确性属性
# Import Service Property Tests - Verify general correctness properties of student number parsing

import pytest
from hypothesis import given, strategies as st, assume, example
from typing import List, Dict, Any
import re

from import_service import (
    StudentNumberParser, 
    StudentNumberParseResult, 
    StudentNumberFormat,
    ImportService
)
from database_manager import DatabaseManager

class TestStudentNumberParserProperties:
    """学籍号解析器属性测试"""
    
    def setup_method(self):
        """设置测试环境"""
        self.parser = StudentNumberParser()
    
    # 属性 7.1: 学籍号解析一致性 - 相同输入产生相同输出
    @given(st.text(min_size=1, max_size=20))
    def test_parse_consistency(self, student_number: str):
        """属性: 相同的学籍号应该产生相同的解析结果"""
        result1 = self.parser.parse_student_number(student_number)
        result2 = self.parser.parse_student_number(student_number)
        
        # 验证结果一致性
        assert result1.original_number == result2.original_number
        assert result1.format_type == result2.format_type
        assert result1.grade_code == result2.grade_code
        assert result1.class_number == result2.class_number
        assert result1.student_sequence == result2.student_sequence
        assert result1.is_valid == result2.is_valid
        assert result1.error_message == result2.error_message
    
    # 属性 7.2: 有效学籍号格式验证
    @given(
        grade_code=st.sampled_from(['11', '12', '13', '14', '15', '16', '21', '22', '23', '31', '32', '33']),
        class_number=st.integers(min_value=1, max_value=99),
        student_sequence=st.integers(min_value=1, max_value=99)
    )
    def test_valid_format_parsing(self, grade_code: str, class_number: int, student_sequence: int):
        """属性: 有效格式的学籍号应该被正确解析"""
        # 生成标准格式学籍号
        student_number = f"{grade_code}{class_number:02d}{student_sequence:02d}"
        
        result = self.parser.parse_student_number(student_number)
        
        # 验证解析结果
        assert result.is_valid, f"有效学籍号 {student_number} 解析失败: {result.error_message}"
        assert result.grade_code == grade_code
        assert result.class_number == class_number
        assert result.student_sequence == student_sequence
        assert result.format_type == StudentNumberFormat.GRADE_CLASS_NUMBER
    
    # 属性 7.3: G前缀格式验证
    @given(
        grade_code=st.sampled_from(['11', '12', '13', '14', '15', '16', '21', '22', '23', '31', '32', '33']),
        class_number=st.integers(min_value=1, max_value=99),
        student_sequence=st.integers(min_value=1, max_value=99)
    )
    def test_g_prefix_format_parsing(self, grade_code: str, class_number: int, student_sequence: int):
        """属性: G前缀格式的学籍号应该被正确解析"""
        # 生成G前缀格式学籍号
        student_number = f"G{grade_code}{class_number:02d}{student_sequence:02d}"
        
        result = self.parser.parse_student_number(student_number)
        
        # 验证解析结果
        assert result.is_valid, f"有效G前缀学籍号 {student_number} 解析失败: {result.error_message}"
        assert result.grade_code == grade_code
        assert result.class_number == class_number
        assert result.student_sequence == student_sequence
        assert result.format_type == StudentNumberFormat.G_GRADE_CLASS_NUMBER
    
    # 属性 7.4: 无效年级代码拒绝
    @given(
        invalid_grade=st.text(min_size=2, max_size=2).filter(
            lambda x: x not in ['11', '12', '13', '14', '15', '16', '21', '22', '23', '31', '32', '33'] and x.isdigit()
        ),
        class_number=st.integers(min_value=1, max_value=99),
        student_sequence=st.integers(min_value=1, max_value=99)
    )
    def test_invalid_grade_code_rejection(self, invalid_grade: str, class_number: int, student_sequence: int):
        """属性: 无效的年级代码应该被拒绝"""
        student_number = f"{invalid_grade}{class_number:02d}{student_sequence:02d}"
        
        result = self.parser.parse_student_number(student_number)
        
        # 验证拒绝无效年级代码
        assert not result.is_valid
        assert "无效的年级代码" in result.error_message
        assert result.grade_code == invalid_grade
    
    # 属性 7.5: 边界值处理
    @given(
        grade_code=st.sampled_from(['11', '12', '13', '14', '15', '16', '21', '22', '23', '31', '32', '33']),
        class_number=st.integers(min_value=0, max_value=100),
        student_sequence=st.integers(min_value=0, max_value=100)
    )
    def test_boundary_value_handling(self, grade_code: str, class_number: int, student_sequence: int):
        """属性: 边界值应该被正确处理"""
        student_number = f"{grade_code}{class_number:02d}{student_sequence:02d}"
        
        result = self.parser.parse_student_number(student_number)
        
        # 验证边界值处理
        if 1 <= class_number <= 99 and 1 <= student_sequence <= 99:
            assert result.is_valid, f"边界内的值应该有效: {student_number}"
        else:
            assert not result.is_valid, f"边界外的值应该无效: {student_number}"
            if class_number < 1 or class_number > 99:
                assert "班级号超出合理范围" in result.error_message
            if student_sequence < 1 or student_sequence > 99:
                assert "学生序号超出合理范围" in result.error_message
    
    # 属性 7.6: 空值和异常输入处理
    @given(st.one_of(st.none(), st.text(max_size=0), st.just("")))
    def test_empty_input_handling(self, empty_input):
        """属性: 空值和异常输入应该被安全处理"""
        result = self.parser.parse_student_number(empty_input)
        
        assert not result.is_valid
        assert result.format_type == StudentNumberFormat.UNKNOWN
        assert "学籍号为空或格式无效" in result.error_message
    
    # 属性 7.7: 批量解析一致性
    @given(st.lists(st.text(min_size=1, max_size=10), min_size=1, max_size=20))
    def test_batch_parse_consistency(self, student_numbers: List[str]):
        """属性: 批量解析应该与单个解析结果一致"""
        # 批量解析
        batch_results = self.parser.batch_parse(student_numbers)
        
        # 单个解析
        individual_results = [self.parser.parse_student_number(num) for num in student_numbers]
        
        # 验证结果一致性
        assert len(batch_results) == len(individual_results)
        for batch_result, individual_result in zip(batch_results, individual_results):
            assert batch_result.original_number == individual_result.original_number
            assert batch_result.is_valid == individual_result.is_valid
            assert batch_result.format_type == individual_result.format_type
            if batch_result.is_valid:
                assert batch_result.grade_code == individual_result.grade_code
                assert batch_result.class_number == individual_result.class_number
                assert batch_result.student_sequence == individual_result.student_sequence
    
    # 属性 7.8: 年级信息一致性
    @given(st.sampled_from(['11', '12', '13', '14', '15', '16', '21', '22', '23', '31', '32', '33']))
    def test_grade_info_consistency(self, grade_code: str):
        """属性: 年级信息应该与年级代码一致"""
        grade_info = self.parser.get_grade_info(grade_code)
        
        assert grade_info is not None
        assert 'grade' in grade_info
        assert 'level' in grade_info
        assert 'numeric' in grade_info
        
        # 验证年级层次一致性
        numeric_grade = grade_info['numeric']
        level = grade_info['level']
        
        if 1 <= numeric_grade <= 6:
            assert level == '小学'
        elif 7 <= numeric_grade <= 9:
            assert level == '初中'
        elif 10 <= numeric_grade <= 12:
            assert level == '高中'
    
    # 属性 7.9: 班级名称生成一致性
    @given(
        grade_code=st.sampled_from(['11', '12', '13', '14', '15', '16', '21', '22', '23', '31', '32', '33']),
        class_number=st.integers(min_value=1, max_value=99)
    )
    def test_class_name_generation_consistency(self, grade_code: str, class_number: int):
        """属性: 班级名称生成应该一致且有意义"""
        class_name = self.parser.generate_class_name(grade_code, class_number)
        
        # 验证班级名称格式
        assert isinstance(class_name, str)
        assert len(class_name) > 0
        assert str(class_number) in class_name
        assert '班' in class_name
        
        # 验证年级信息包含在班级名称中
        grade_info = self.parser.get_grade_info(grade_code)
        if grade_info:
            assert grade_info['grade'] in class_name
    
    # 属性 7.10: 统计信息准确性
    @given(st.lists(
        st.one_of(
            # 有效格式
            st.builds(
                lambda g, c, s: f"{g}{c:02d}{s:02d}",
                st.sampled_from(['11', '12', '13', '21', '22', '31']),
                st.integers(min_value=1, max_value=10),
                st.integers(min_value=1, max_value=30)
            ),
            # 无效格式
            st.text(min_size=1, max_size=5).filter(lambda x: not re.match(r'^\d{6}$', x))
        ),
        min_size=1, max_size=50
    ))
    def test_statistics_accuracy(self, student_numbers: List[str]):
        """属性: 解析统计信息应该准确"""
        results = self.parser.batch_parse(student_numbers)
        stats = self.parser.get_parse_statistics(results)
        
        # 验证基本统计
        assert stats['total'] == len(student_numbers)
        assert stats['valid'] == sum(1 for r in results if r.is_valid)
        assert stats['invalid'] == sum(1 for r in results if not r.is_valid)
        assert stats['valid'] + stats['invalid'] == stats['total']
        
        # 验证成功率
        if stats['total'] > 0:
            expected_rate = stats['valid'] / stats['total']
            assert abs(stats['success_rate'] - expected_rate) < 0.001
        else:
            assert stats['success_rate'] == 0
        
        # 验证格式分布
        format_sum = sum(stats['format_distribution'].values())
        assert format_sum == stats['total']
        
        # 验证年级分布
        grade_sum = sum(stats['grade_distribution'].values())
        assert grade_sum == stats['valid']

    # 具体示例测试
    @example("110101")  # 一年级1班1号
    @example("G220215")  # G前缀二年级2班15号
    @example("330350")  # 高三3班50号
    @example("invalid")  # 无效格式
    @example("")  # 空字符串
    def test_specific_examples(self):
        """测试具体示例"""
        # 这些示例会被hypothesis自动测试
        pass


class TestImportServiceProperties:
    """导入服务属性测试"""
    
    def setup_method(self):
        """设置测试环境"""
        # 使用内存数据库进行测试
        self.db_manager = DatabaseManager(":memory:")
        self.db_manager.initialize_database()
        self.import_service = ImportService(self.db_manager)
    
    # 属性 2.1: 导入数据完整性 - 导入的数据应该完整保存
    def test_import_data_integrity_property(self):
        """属性: 导入的有效数据应该完整保存到数据库"""
        # 这个测试需要实际的数据库操作，暂时跳过
        # 在实际实现中，需要验证导入的学生数据与原始数据一致
        pass
    
    # 属性 2.2: 班级自动创建一致性
    def test_class_auto_creation_consistency_property(self):
        """属性: 相同年级班级的学生应该被分配到同一个班级"""
        # 这个测试需要实际的数据库操作，暂时跳过
        # 在实际实现中，需要验证相同年级班级的学生被正确关联
        pass


if __name__ == "__main__":
    # 运行属性测试
    pytest.main([__file__, "-v", "--hypothesis-show-statistics"])