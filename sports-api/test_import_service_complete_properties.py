# 导入服务完整属性测试
# Import Service Complete Property Tests

import pytest
from hypothesis import given, strategies as st, assume
from typing import List, Dict, Any
import re

# 导入我们的类（在实际环境中这些会从模块导入）
import sys
import os
sys.path.append('.')

# 直接执行文件来导入类
exec(open('test_complete_import_service.py', encoding='utf-8').read())

class TestImportServiceProperties:
    """导入服务属性测试"""
    
    def setup_method(self):
        """设置测试环境"""
        class MockDatabaseManager:
            pass
        
        self.db_manager = MockDatabaseManager()
        self.import_service = ImportService(self.db_manager)
    
    # 属性 2.1: 导入数据完整性 - 有效数据应该被完整导入
    @given(st.lists(
        st.fixed_dictionaries({
            '学籍号': st.builds(
                lambda g, c, s: f"{g}{c:02d}{s:02d}",
                st.sampled_from(['11', '12', '21', '22', '31', '32']),
                st.integers(min_value=1, max_value=10),
                st.integers(min_value=1, max_value=30)
            ),
            '姓名': st.text(min_size=1, max_size=10, alphabet='张李王赵孙周吴郑')
        }),
        min_size=1, max_size=20
    ))
    def test_import_data_integrity(self, student_data: List[Dict[str, str]]):
        """属性: 有效的学生数据应该被完整导入"""
        result = self.import_service.import_students_from_data(student_data)
        
        # 验证基本完整性
        assert result.total_students == len(student_data)
        assert result.imported_students <= result.total_students
        assert result.created_classes >= 0
        
        # 验证有效数据被导入
        valid_count = sum(1 for r in result.parse_results if r.is_valid)
        assert result.imported_students == valid_count
        
        # 验证成功状态
        if valid_count > 0:
            assert result.success
        
        # 验证班级创建逻辑
        if valid_count > 0:
            assert result.created_classes > 0
    
    # 属性 2.2: 班级自动创建一致性 - 相同年级班级的学生应该被分配到同一个班级
    @given(
        grade_code=st.sampled_from(['11', '12', '21', '22', '31', '32']),
        class_number=st.integers(min_value=1, max_value=5),
        student_count=st.integers(min_value=2, max_value=10)
    )
    def test_class_auto_creation_consistency(self, grade_code: str, class_number: int, student_count: int):
        """属性: 相同年级班级的学生应该被分配到同一个班级"""
        # 生成同一个班级的多个学生
        student_data = []
        for i in range(student_count):
            student_number = f"{grade_code}{class_number:02d}{i+1:02d}"
            student_data.append({
                '学籍号': student_number,
                '姓名': f"学生{i+1}"
            })
        
        result = self.import_service.import_students_from_data(student_data)
        
        # 验证只创建了一个班级
        assert result.created_classes == 1, f"同一班级的学生应该只创建一个班级，实际创建了{result.created_classes}个"
        
        # 验证所有学生都被导入
        assert result.imported_students == student_count
        
        # 验证所有解析结果都指向同一个班级
        valid_results = [r for r in result.parse_results if r.is_valid]
        if valid_results:
            first_result = valid_results[0]
            for result_item in valid_results:
                assert result_item.grade_code == first_result.grade_code
                assert result_item.class_number == first_result.class_number
    
    # 属性 2.3: 多班级创建正确性 - 不同班级应该被正确区分
    @given(st.lists(
        st.tuples(
            st.sampled_from(['11', '12', '21', '22']),  # 年级代码
            st.integers(min_value=1, max_value=5)       # 班级号
        ),
        min_size=2, max_size=8, unique=True
    ))
    def test_multiple_class_creation(self, class_specs: List[tuple]):
        """属性: 不同的班级应该被正确创建和区分"""
        student_data = []
        expected_classes = len(class_specs)
        
        for i, (grade_code, class_number) in enumerate(class_specs):
            student_number = f"{grade_code}{class_number:02d}01"
            student_data.append({
                '学籍号': student_number,
                '姓名': f"学生{i+1}"
            })
        
        result = self.import_service.import_students_from_data(student_data)
        
        # 验证创建了正确数量的班级
        assert result.created_classes == expected_classes, \
            f"应该创建{expected_classes}个班级，实际创建了{result.created_classes}个"
        
        # 验证所有学生都被导入
        assert result.imported_students == len(student_data)
        
        # 验证班级键的唯一性
        valid_results = [r for r in result.parse_results if r.is_valid]
        class_keys = set()
        for result_item in valid_results:
            class_key = f"{result_item.grade_code}_{result_item.class_number:02d}"
            class_keys.add(class_key)
        
        assert len(class_keys) == expected_classes
    
    # 属性 2.4: 错误处理完整性 - 无效数据应该被正确处理
    @given(st.lists(
        st.one_of(
            # 有效数据
            st.fixed_dictionaries({
                '学籍号': st.builds(
                    lambda g, c, s: f"{g}{c:02d}{s:02d}",
                    st.sampled_from(['11', '12', '21']),
                    st.integers(min_value=1, max_value=3),
                    st.integers(min_value=1, max_value=10)
                ),
                '姓名': st.text(min_size=1, max_size=5)
            }),
            # 无效学籍号
            st.fixed_dictionaries({
                '学籍号': st.text(min_size=1, max_size=10).filter(
                    lambda x: not re.match(r'^(G?\d{6}|\d{8,10})$', x)
                ),
                '姓名': st.text(min_size=1, max_size=5)
            }),
            # 缺少学籍号
            st.fixed_dictionaries({
                '姓名': st.text(min_size=1, max_size=5)
            })
        ),
        min_size=1, max_size=15
    ))
    def test_error_handling_completeness(self, mixed_data: List[Dict[str, str]]):
        """属性: 混合有效和无效数据应该被正确处理"""
        result = self.import_service.import_students_from_data(mixed_data)
        
        # 验证总数正确
        assert result.total_students == len(mixed_data)
        
        # 验证导入数量不超过总数
        assert result.imported_students <= result.total_students
        
        # 验证解析结果数量
        assert len(result.parse_results) <= len(mixed_data)
        
        # 验证有效和无效数量的一致性
        valid_count = sum(1 for r in result.parse_results if r.is_valid)
        invalid_count = sum(1 for r in result.parse_results if not r.is_valid)
        
        assert result.imported_students == valid_count
        
        # 验证错误信息
        if invalid_count > 0 or len(result.parse_results) < len(mixed_data):
            assert len(result.errors) > 0
    
    # 属性 2.5: 空数据处理 - 空数据应该被安全处理
    @given(st.one_of(
        st.just([]),
        st.just(None),
        st.lists(st.just({}), max_size=3),
        st.lists(st.fixed_dictionaries({'其他字段': st.text()}), max_size=3)
    ))
    def test_empty_data_handling(self, empty_or_invalid_data):
        """属性: 空数据或无效数据应该被安全处理"""
        result = self.import_service.import_students_from_data(empty_or_invalid_data)
        
        # 验证安全处理
        assert result.imported_students == 0
        assert result.created_classes == 0
        assert not result.success
        assert len(result.errors) > 0
        
        # 验证总数计算
        if empty_or_invalid_data is None:
            assert result.total_students == 0
        else:
            assert result.total_students == len(empty_or_invalid_data)
    
    # 属性 2.6: 班级名称生成一致性
    @given(
        grade_code=st.sampled_from(['11', '12', '21', '22', '31', '32']),
        class_number=st.integers(min_value=1, max_value=20)
    )
    def test_class_name_generation_consistency(self, grade_code: str, class_number: int):
        """属性: 班级名称生成应该一致且有意义"""
        parser = StudentNumberParser()
        class_name = parser.generate_class_name(grade_code, class_number)
        
        # 验证班级名称格式
        assert isinstance(class_name, str)
        assert len(class_name) > 0
        assert str(class_number) in class_name
        assert '班' in class_name
        
        # 验证年级信息
        grade_info = parser.get_grade_info(grade_code)
        if grade_info:
            assert grade_info['grade'] in class_name
        
        # 验证一致性 - 相同输入产生相同输出
        class_name2 = parser.generate_class_name(grade_code, class_number)
        assert class_name == class_name2


if __name__ == "__main__":
    # 运行属性测试
    pytest.main([__file__, "-v", "--hypothesis-show-statistics"])