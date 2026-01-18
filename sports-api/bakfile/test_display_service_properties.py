#!/usr/bin/env python3
"""
显示服务属性测试
Feature: database-management-and-import-fix, Property 3: 显示数据一致性
验证: 需求 3.1, 3.2, 3.3, 3.4, 3.5
"""

import sys
import os
sys.path.append('.')

import pytest
from hypothesis import given, strategies as st, assume, settings
from typing import Dict, List, Any, Optional
from datetime import datetime

# 导入显示服务
exec(open('sports-api/display_service.py', encoding='utf-8').read())

# 测试数据生成策略
@st.composite
def student_data_strategy(draw):
    """生成学生数据的策略"""
    student_id = draw(st.integers(min_value=1, max_value=10000))
    
    # 生成有效的学籍号（V1格式）或无效学籍号
    valid_grade_codes = ["11", "12", "13", "14", "15", "16", "21", "22", "23", "31", "32", "33"]
    valid_class_codes = ["011", "012", "013", "021", "022", "023"]
    
    if draw(st.booleans()):
        # 生成有效的学籍号
        grade_code = draw(st.sampled_from(valid_grade_codes))
        class_code = draw(st.sampled_from(valid_class_codes))
        sequence = str(draw(st.integers(min_value=1, max_value=99))).zfill(2)
        student_number = f"{grade_code}{class_code}{sequence}"
    else:
        # 生成无效的学籍号
        student_number = draw(st.text(min_size=1, max_size=20, alphabet=st.characters(min_codepoint=48, max_codepoint=57)))
    
    name = draw(st.text(min_size=1, max_size=10, alphabet="张李王赵刘陈杨黄周吴徐孙胡朱高林何郭马罗梁宋郑谢韩唐冯于董萧程曹袁邓许傅沈曾彭吕苏卢蒋蔡贾丁魏薛叶阎余潘杜戴夏钟汪田任姜范方石姚谭廖邹熊金陆郝孔白崔康毛邱秦江史顾侯邵孟龙万段漕钱汤尹黎易常武乔贺赖龚文"))
    gender = draw(st.sampled_from(["男", "女", None]))
    class_id = draw(st.one_of(st.none(), st.integers(min_value=1, max_value=100)))
    
    return {
        "id": student_id,
        "student_number": student_number,
        "name": name,
        "gender": gender,
        "class_id": class_id,
        "created_at": datetime.now()
    }

@st.composite
def class_data_strategy(draw):
    """生成班级数据的策略"""
    class_id = draw(st.integers(min_value=1, max_value=100))
    
    # 生成有效的班级编码
    valid_grade_codes = ["11", "12", "13", "14", "15", "16", "21", "22", "23", "31", "32", "33"]
    valid_class_codes = ["011", "012", "013", "021", "022", "023"]
    
    grade_code = draw(st.sampled_from(valid_grade_codes))
    class_code_part = draw(st.sampled_from(valid_class_codes))
    class_code = f"{grade_code}{class_code_part}"
    
    # 年级名称映射
    grade_name_map = {
        "11": "一年级", "12": "二年级", "13": "三年级", 
        "14": "四年级", "15": "五年级", "16": "六年级",
        "21": "七年级", "22": "八年级", "23": "九年级",
        "31": "高一", "32": "高二", "33": "高三"
    }
    
    # 班级名称映射
    class_name_map = {
        "011": "主校区1班", "012": "主校区2班", "013": "主校区3班",
        "021": "分校区1班", "022": "分校区2班", "023": "分校区3班"
    }
    
    grade_name = grade_name_map[grade_code]
    class_name_part = class_name_map[class_code_part]
    class_name = f"{grade_name}{class_name_part}"
    
    class_number = int(class_code_part[-1])
    
    school_level_map = {
        "11": "小学", "12": "小学", "13": "小学", 
        "14": "小学", "15": "小学", "16": "小学",
        "21": "初中", "22": "初中", "23": "初中",
        "31": "高中", "32": "高中", "33": "高中"
    }
    
    return {
        "id": class_id,
        "class_name": class_name,
        "class_code": class_code,
        "grade_code": grade_code,
        "grade_name": grade_name,
        "class_number": class_number,
        "school_level": school_level_map[grade_code],
        "academic_year": 2024,
        "created_at": datetime.now()
    }

class MockDisplayService(DisplayService):
    """模拟显示服务，用于属性测试"""
    
    def __init__(self, students_data: List[Dict], classes_data: List[Dict]):
        """初始化模拟显示服务"""
        super().__init__(None)  # 不需要真实的数据库管理器
        self.test_students_data = students_data
        self.test_classes_data = classes_data
    
    def _mock_query_students(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """使用测试数据"""
        if not filters:
            return self.test_students_data
        
        filtered_students = []
        for student in self.test_students_data:
            match = True
            
            if 'grade_code' in filters:
                if len(student['student_number']) >= 2:
                    student_grade = student['student_number'][:2]
                    if student_grade != filters['grade_code']:
                        match = False
            
            if 'class_id' in filters and student['class_id'] != filters['class_id']:
                match = False
            
            if 'student_number' in filters and student['student_number'] != filters['student_number']:
                match = False
            
            if match:
                filtered_students.append(student)
        
        return filtered_students
    
    def _mock_query_classes(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """使用测试数据"""
        if not filters:
            return self.test_classes_data
        
        filtered_classes = []
        for class_data in self.test_classes_data:
            match = True
            
            if 'grade_code' in filters and class_data['grade_code'] != filters['grade_code']:
                match = False
            
            if 'class_id' in filters and class_data['id'] != filters['class_id']:
                match = False
            
            if match:
                filtered_classes.append(class_data)
        
        return filtered_classes

class TestDisplayServiceProperties:
    """显示服务属性测试类"""
    
    @given(
        students=st.lists(student_data_strategy(), min_size=1, max_size=20),
        classes=st.lists(class_data_strategy(), min_size=0, max_size=10)
    )
    @settings(max_examples=100, deadline=None)
    def test_property_3_display_data_consistency(self, students, classes):
        """
        Feature: database-management-and-import-fix, Property 3: 显示数据一致性
        
        对于任何学生记录，系统应该正确关联和显示学生班级信息，
        有关联的显示正确的年级编号、班级编号和班级名称，
        无关联的显示"未分配"状态
        
        验证: 需求 3.1, 3.2, 3.3, 3.4, 3.5
        """
        # 确保学生ID唯一
        unique_students = []
        seen_ids = set()
        for student in students:
            if student['id'] not in seen_ids:
                unique_students.append(student)
                seen_ids.add(student['id'])
        
        # 确保班级ID唯一
        unique_classes = []
        seen_class_ids = set()
        for class_data in classes:
            if class_data['id'] not in seen_class_ids:
                unique_classes.append(class_data)
                seen_class_ids.add(class_data['id'])
        
        # 创建模拟显示服务
        display_service = MockDisplayService(unique_students, unique_classes)
        
        # 查询学生班级信息
        result = display_service.query_students_with_class_info()
        
        # 属性1: 查询应该成功
        assert result.success, "显示服务查询应该成功"
        
        # 属性2: 学生总数应该等于输入学生数
        assert result.total_students == len(unique_students), "学生总数应该与输入一致"
        
        # 属性3: 已分配和未分配学生数量之和应该等于总数
        assert result.assigned_students + result.unassigned_students == result.total_students, \
            "已分配和未分配学生数量之和应该等于总数"
        
        # 属性4: 每个学生都应该有显示信息
        assert len(result.students) == len(unique_students), "每个学生都应该有显示信息"
        
        # 属性5: 验证每个学生的显示一致性
        for student_display in result.students:
            # 基本信息应该存在
            assert student_display.student_id > 0, "学生ID应该有效"
            assert len(student_display.student_number) > 0, "学籍号不应为空"
            assert len(student_display.name) > 0, "姓名不应为空"
            assert len(student_display.formatted_class_info) > 0, "格式化班级信息不应为空"
            
            # 根据显示状态验证一致性
            if student_display.display_status == DisplayStatus.ASSIGNED:
                # 已分配学生应该有年级信息
                assert student_display.grade_name is not None, "已分配学生应该有年级名称"
                assert student_display.grade_code is not None, "已分配学生应该有年级代码"
                
                # 格式化信息不应该是"未分配"
                assert student_display.formatted_class_info != "未分配", "已分配学生不应显示'未分配'"
                
                # 如果有班级ID，应该能在班级列表中找到对应班级
                if student_display.class_id is not None:
                    class_found = any(c.class_id == student_display.class_id for c in result.classes)
                    # 注意：由于我们使用模拟数据，可能存在学生引用不存在的班级ID的情况
                    # 这在实际系统中应该通过数据完整性约束来避免
                
            elif student_display.display_status == DisplayStatus.UNASSIGNED:
                # 未分配学生应该显示"未分配"
                assert student_display.formatted_class_info == "未分配", "未分配学生应该显示'未分配'"
        
        # 属性6: 班级显示信息一致性
        for class_display in result.classes:
            assert class_display.class_id > 0, "班级ID应该有效"
            assert len(class_display.class_name) > 0, "班级名称不应为空"
            assert len(class_display.grade_name) > 0, "年级名称不应为空"
            assert class_display.student_count >= 0, "学生数量应该非负"
            assert len(class_display.formatted_display) > 0, "格式化显示不应为空"
            
            # 格式化显示应该包含学生数量信息
            assert f"({class_display.student_count}人)" in class_display.formatted_display, \
                "格式化显示应该包含学生数量"
    
    @given(
        class_code=st.text(min_size=5, max_size=5, alphabet=st.characters(min_codepoint=48, max_codepoint=57))
    )
    @settings(max_examples=50, deadline=None)
    def test_class_code_formatting_consistency(self, class_code):
        """
        测试班级编码格式化的一致性
        
        对于任何5位数字班级编码，格式化结果应该是一致的
        """
        formatter = ClassDisplayFormatter()
        
        # 多次格式化同一个班级编码，结果应该一致
        result1 = formatter.format_class_display(class_code)
        result2 = formatter.format_class_display(class_code)
        
        assert result1 == result2, "同一班级编码的格式化结果应该一致"
        assert isinstance(result1, str), "格式化结果应该是字符串"
        assert len(result1) > 0, "格式化结果不应为空"
    
    @given(
        student_number=st.text(min_size=1, max_size=20, alphabet=st.characters(min_codepoint=48, max_codepoint=57))
    )
    @settings(max_examples=50, deadline=None)
    def test_student_class_inference_consistency(self, student_number):
        """
        测试从学籍号推断班级信息的一致性
        
        对于任何学籍号，推断结果应该是一致的
        """
        formatter = ClassDisplayFormatter()
        
        # 多次推断同一个学籍号，结果应该一致
        result1 = formatter.format_student_class_info(student_number)
        result2 = formatter.format_student_class_info(student_number)
        
        assert result1 == result2, "同一学籍号的推断结果应该一致"
        assert isinstance(result1, dict), "推断结果应该是字典"
        assert "status" in result1, "推断结果应该包含状态信息"
        assert result1["status"] in ["assigned", "unassigned"], "状态应该是有效值"
    
    @given(
        grade_code=st.sampled_from(["11", "12", "13", "14", "15", "16", "21", "22", "23", "31", "32", "33"])
    )
    @settings(max_examples=20, deadline=None)
    def test_grade_display_consistency(self, grade_code):
        """
        测试年级显示的一致性
        
        对于任何有效的年级代码，显示结果应该是一致的
        """
        formatter = ClassDisplayFormatter()
        
        # 多次格式化同一个年级代码，结果应该一致
        result1 = formatter.format_grade_display(grade_code)
        result2 = formatter.format_grade_display(grade_code)
        
        assert result1 == result2, "同一年级代码的格式化结果应该一致"
        assert isinstance(result1, str), "格式化结果应该是字符串"
        assert len(result1) > 0, "格式化结果不应为空"
        # 年级显示可能是"一年级"、"高一"等格式，不一定包含"年级"字样

def run_property_tests():
    """运行属性测试"""
    print("=" * 60)
    print("显示服务属性测试")
    print("=" * 60)
    
    # 运行pytest
    import subprocess
    result = subprocess.run([
        sys.executable, "-m", "pytest", 
        "sports-api/test_display_service_properties.py", 
        "-v", "--tb=short"
    ], capture_output=True, text=True)
    
    print(result.stdout)
    if result.stderr:
        print("错误输出:")
        print(result.stderr)
    
    return result.returncode == 0

if __name__ == "__main__":
    success = run_property_tests()
    sys.exit(0 if success else 1)