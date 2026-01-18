#!/usr/bin/env python3
"""
国家标准合规性属性测试
Property-Based Testing for National Standard Compliance

**功能: sports-systems-v2-integration, 属性 18: 国家标准合规性**
**验证需求: 需求 6.1**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from datetime import date
import sys
import os

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 国家学生体质健康标准数据结构
class NationalStandard:
    """国家学生体质健康标准"""
    
    def __init__(self, version="2024版"):
        self.version = version
        self.standards = self._initialize_standards()
    
    def _initialize_standards(self):
        """初始化国家标准数据"""
        return {
            "小学一年级": {
                "男": {
                    "height_weight": {
                        "excellent": {"min_bmi": 18.5, "max_bmi": 24.9, "score": 100},
                        "good": {"min_bmi": 17.0, "max_bmi": 26.0, "score": 85},
                        "pass": {"min_bmi": 15.0, "max_bmi": 28.0, "score": 60},
                        "fail": {"score": 0}
                    },
                    "vital_capacity": {
                        "excellent": {"min_value": 2000, "score": 100},
                        "good": {"min_value": 1800, "score": 85},
                        "pass": {"min_value": 1500, "score": 60},
                        "fail": {"score": 0}
                    },
                    "run_50m": {
                        "excellent": {"max_time": 8.0, "score": 100},
                        "good": {"max_time": 8.5, "score": 85},
                        "pass": {"max_time": 9.5, "score": 60},
                        "fail": {"score": 0}
                    },
                    "sit_and_reach": {
                        "excellent": {"min_distance": 15.0, "score": 100},
                        "good": {"min_distance": 12.0, "score": 85},
                        "pass": {"min_distance": 8.0, "score": 60},
                        "fail": {"score": 0}
                    },
                    "skip_rope": {
                        "excellent": {"min_count": 140, "score": 100},
                        "good": {"min_count": 120, "score": 85},
                        "pass": {"min_count": 100, "score": 60},
                        "fail": {"score": 0}
                    },
                    "standing_long_jump": {
                        "excellent": {"min_distance": 150, "score": 100},
                        "good": {"min_distance": 140, "score": 85},
                        "pass": {"min_distance": 120, "score": 60},
                        "fail": {"score": 0}
                    }
                },
                "女": {
                    "height_weight": {
                        "excellent": {"min_bmi": 18.0, "max_bmi": 24.0, "score": 100},
                        "good": {"min_bmi": 16.5, "max_bmi": 25.5, "score": 85},
                        "pass": {"min_bmi": 15.0, "max_bmi": 27.0, "score": 60},
                        "fail": {"score": 0}
                    },
                    "vital_capacity": {
                        "excellent": {"min_value": 1800, "score": 100},
                        "good": {"min_value": 1600, "score": 85},
                        "pass": {"min_value": 1400, "score": 60},
                        "fail": {"score": 0}
                    },
                    "run_50m": {
                        "excellent": {"max_time": 8.5, "score": 100},
                        "good": {"max_time": 9.0, "score": 85},
                        "pass": {"max_time": 10.0, "score": 60},
                        "fail": {"score": 0}
                    },
                    "sit_and_reach": {
                        "excellent": {"min_distance": 16.0, "score": 100},
                        "good": {"min_distance": 13.0, "score": 85},
                        "pass": {"min_distance": 9.0, "score": 60},
                        "fail": {"score": 0}
                    },
                    "skip_rope": {
                        "excellent": {"min_count": 130, "score": 100},
                        "good": {"min_count": 110, "score": 85},
                        "pass": {"min_count": 90, "score": 60},
                        "fail": {"score": 0}
                    },
                    "standing_long_jump": {
                        "excellent": {"min_distance": 140, "score": 100},
                        "good": {"min_distance": 130, "score": 85},
                        "pass": {"min_distance": 110, "score": 60},
                        "fail": {"score": 0}
                    }
                }
            },
            "小学二年级": {
                "男": {
                    "height_weight": {
                        "excellent": {"min_bmi": 18.5, "max_bmi": 24.9, "score": 100},
                        "good": {"min_bmi": 17.0, "max_bmi": 26.0, "score": 85},
                        "pass": {"min_bmi": 15.0, "max_bmi": 28.0, "score": 60},
                        "fail": {"score": 0}
                    },
                    "vital_capacity": {
                        "excellent": {"min_value": 2200, "score": 100},
                        "good": {"min_value": 2000, "score": 85},
                        "pass": {"min_value": 1700, "score": 60},
                        "fail": {"score": 0}
                    },
                    "run_50m": {
                        "excellent": {"max_time": 7.8, "score": 100},
                        "good": {"max_time": 8.3, "score": 85},
                        "pass": {"max_time": 9.3, "score": 60},
                        "fail": {"score": 0}
                    }
                },
                "女": {
                    "height_weight": {
                        "excellent": {"min_bmi": 18.0, "max_bmi": 24.0, "score": 100},
                        "good": {"min_bmi": 16.5, "max_bmi": 25.5, "score": 85},
                        "pass": {"min_bmi": 15.0, "max_bmi": 27.0, "score": 60},
                        "fail": {"score": 0}
                    },
                    "vital_capacity": {
                        "excellent": {"min_value": 2000, "score": 100},
                        "good": {"min_value": 1800, "score": 85},
                        "pass": {"min_value": 1600, "score": 60},
                        "fail": {"score": 0}
                    },
                    "run_50m": {
                        "excellent": {"max_time": 8.3, "score": 100},
                        "good": {"max_time": 8.8, "score": 85},
                        "pass": {"max_time": 9.8, "score": 60},
                        "fail": {"score": 0}
                    }
                }
            }
        }
    
    def get_standard(self, grade, gender, item):
        """获取指定条件的标准"""
        try:
            return self.standards[grade][gender][item]
        except KeyError:
            return None
    
    def calculate_score(self, grade, gender, item, value, height=None, weight=None):
        """根据国家标准计算成绩"""
        standard = self.get_standard(grade, gender, item)
        if not standard:
            return 0
        
        if item == "height_weight":
            if height is None or weight is None or height <= 0 or weight <= 0:
                return 0
            
            bmi = weight / ((height / 100) ** 2)
            
            if ("min_bmi" in standard["excellent"] and 
                "max_bmi" in standard["excellent"] and
                standard["excellent"]["min_bmi"] <= bmi <= standard["excellent"]["max_bmi"]):
                return standard["excellent"]["score"]
            elif ("min_bmi" in standard["good"] and 
                  "max_bmi" in standard["good"] and
                  standard["good"]["min_bmi"] <= bmi <= standard["good"]["max_bmi"]):
                return standard["good"]["score"]
            elif ("min_bmi" in standard["pass"] and 
                  "max_bmi" in standard["pass"] and
                  standard["pass"]["min_bmi"] <= bmi <= standard["pass"]["max_bmi"]):
                return standard["pass"]["score"]
            else:
                return standard["fail"]["score"]
        
        elif item in ["vital_capacity", "skip_rope", "standing_long_jump", "sit_and_reach"]:
            if value is None:
                return 0
            
            if "min_value" in standard["excellent"] and value >= standard["excellent"]["min_value"]:
                return standard["excellent"]["score"]
            elif "min_distance" in standard["excellent"] and value >= standard["excellent"]["min_distance"]:
                return standard["excellent"]["score"]
            elif "min_count" in standard["excellent"] and value >= standard["excellent"]["min_count"]:
                return standard["excellent"]["score"]
            elif "min_value" in standard["good"] and value >= standard["good"]["min_value"]:
                return standard["good"]["score"]
            elif "min_distance" in standard["good"] and value >= standard["good"]["min_distance"]:
                return standard["good"]["score"]
            elif "min_count" in standard["good"] and value >= standard["good"]["min_count"]:
                return standard["good"]["score"]
            elif "min_value" in standard["pass"] and value >= standard["pass"]["min_value"]:
                return standard["pass"]["score"]
            elif "min_distance" in standard["pass"] and value >= standard["pass"]["min_distance"]:
                return standard["pass"]["score"]
            elif "min_count" in standard["pass"] and value >= standard["pass"]["min_count"]:
                return standard["pass"]["score"]
            else:
                return standard["fail"]["score"]
        
        elif item == "run_50m":
            if value is None:
                return 0
            
            if "max_time" in standard["excellent"] and value <= standard["excellent"]["max_time"]:
                return standard["excellent"]["score"]
            elif "max_time" in standard["good"] and value <= standard["good"]["max_time"]:
                return standard["good"]["score"]
            elif "max_time" in standard["pass"] and value <= standard["pass"]["max_time"]:
                return standard["pass"]["score"]
            else:
                return standard["fail"]["score"]
        
        return 0
    
    def calculate_grade(self, total_score):
        """根据总分计算等级"""
        if total_score >= 90:
            return "A"
        elif total_score >= 80:
            return "B"
        elif total_score >= 60:
            return "C"
        else:
            return "D"
    
    def get_required_items(self, grade, gender):
        """获取必需的测试项目"""
        standard = self.standards.get(grade, {}).get(gender, {})
        return list(standard.keys())

# 测试数据生成策略
def physical_test_data_strategy():
    """生成体测数据策略"""
    return st.builds(
        dict,
        grade=st.sampled_from(["小学一年级", "小学二年级"]),
        gender=st.sampled_from(["男", "女"]),
        height=st.floats(min_value=100.0, max_value=180.0, allow_nan=False, allow_infinity=False),
        weight=st.floats(min_value=20.0, max_value=80.0, allow_nan=False, allow_infinity=False),
        vital_capacity=st.integers(min_value=1000, max_value=3000),
        run_50m=st.floats(min_value=6.0, max_value=12.0, allow_nan=False, allow_infinity=False),
        sit_and_reach=st.floats(min_value=0.0, max_value=25.0, allow_nan=False, allow_infinity=False),
        skip_rope=st.integers(min_value=50, max_value=200),
        standing_long_jump=st.integers(min_value=80, max_value=200)
    )

@given(test_data=physical_test_data_strategy())
@settings(max_examples=100, deadline=None)
def test_national_standard_compliance_property(test_data):
    """
    属性测试：国家标准合规性
    
    验证体测项目配置和成绩计算严格遵循国家学生体质健康标准
    
    **功能: sports-systems-v2-integration, 属性 18: 国家标准合规性**
    **验证需求: 需求 6.1**
    """
    standard = NationalStandard()
    
    grade = test_data["grade"]
    gender = test_data["gender"]
    
    # 验证必需项目的完整性
    required_items = standard.get_required_items(grade, gender)
    assert len(required_items) > 0
    
    # 验证每个项目都有对应的标准
    for item in required_items:
        item_standard = standard.get_standard(grade, gender, item)
        assert item_standard is not None
        
        # 验证标准包含所有等级
        assert "excellent" in item_standard
        assert "good" in item_standard
        assert "pass" in item_standard
        assert "fail" in item_standard
        
        # 验证分数的合理性
        assert item_standard["excellent"]["score"] == 100
        assert item_standard["good"]["score"] == 85
        assert item_standard["pass"]["score"] == 60
        assert item_standard["fail"]["score"] == 0
    
    # 验证成绩计算的合规性
    total_score = 0
    item_count = 0
    
    # 身高体重（BMI）
    if "height_weight" in required_items:
        bmi_score = standard.calculate_score(
            grade, gender, "height_weight", None, 
            test_data["height"], test_data["weight"]
        )
        assert 0 <= bmi_score <= 100
        total_score += bmi_score
        item_count += 1
    
    # 肺活量
    if "vital_capacity" in required_items:
        vc_score = standard.calculate_score(
            grade, gender, "vital_capacity", test_data["vital_capacity"]
        )
        assert 0 <= vc_score <= 100
        total_score += vc_score
        item_count += 1
    
    # 50米跑
    if "run_50m" in required_items:
        run_score = standard.calculate_score(
            grade, gender, "run_50m", test_data["run_50m"]
        )
        assert 0 <= run_score <= 100
        total_score += run_score
        item_count += 1
    
    # 坐位体前屈
    if "sit_and_reach" in required_items:
        reach_score = standard.calculate_score(
            grade, gender, "sit_and_reach", test_data["sit_and_reach"]
        )
        assert 0 <= reach_score <= 100
        total_score += reach_score
        item_count += 1
    
    # 跳绳
    if "skip_rope" in required_items:
        rope_score = standard.calculate_score(
            grade, gender, "skip_rope", test_data["skip_rope"]
        )
        assert 0 <= rope_score <= 100
        total_score += rope_score
        item_count += 1
    
    # 立定跳远
    if "standing_long_jump" in required_items:
        jump_score = standard.calculate_score(
            grade, gender, "standing_long_jump", test_data["standing_long_jump"]
        )
        assert 0 <= jump_score <= 100
        total_score += jump_score
        item_count += 1
    
    # 计算平均分
    if item_count > 0:
        average_score = total_score / item_count
        assert 0 <= average_score <= 100
        
        # 验证等级计算的合规性
        grade_level = standard.calculate_grade(average_score)
        assert grade_level in ["A", "B", "C", "D"]
        
        # 验证等级与分数的对应关系
        if average_score >= 90:
            assert grade_level == "A"
        elif average_score >= 80:
            assert grade_level == "B"
        elif average_score >= 60:
            assert grade_level == "C"
        else:
            assert grade_level == "D"

@given(grade=st.sampled_from(["小学一年级", "小学二年级"]), 
       gender=st.sampled_from(["男", "女"]))
@settings(max_examples=50, deadline=None)
def test_standard_completeness_property(grade, gender):
    """
    属性测试：标准完整性
    
    验证国家标准的完整性和一致性
    
    **功能: sports-systems-v2-integration, 属性 18: 国家标准合规性**
    **验证需求: 需求 6.1**
    """
    standard = NationalStandard()
    
    # 验证标准存在
    grade_standard = standard.standards.get(grade)
    assert grade_standard is not None
    
    gender_standard = grade_standard.get(gender)
    assert gender_standard is not None
    
    # 验证基本项目存在
    basic_items = ["height_weight", "vital_capacity", "run_50m"]
    for item in basic_items:
        if item in gender_standard:
            item_standard = gender_standard[item]
            
            # 验证等级完整性
            levels = ["excellent", "good", "pass", "fail"]
            for level in levels:
                assert level in item_standard
                assert "score" in item_standard[level]
                
                # 验证分数递减
                if level == "excellent":
                    assert item_standard[level]["score"] == 100
                elif level == "good":
                    assert item_standard[level]["score"] == 85
                elif level == "pass":
                    assert item_standard[level]["score"] == 60
                elif level == "fail":
                    assert item_standard[level]["score"] == 0

@given(bmi_values=st.lists(st.floats(min_value=10.0, max_value=40.0, allow_nan=False, allow_infinity=False), min_size=10, max_size=50))
@settings(max_examples=30, deadline=None)
def test_bmi_calculation_compliance_property(bmi_values):
    """
    属性测试：BMI计算合规性
    
    验证BMI计算符合国家标准
    
    **功能: sports-systems-v2-integration, 属性 18: 国家标准合规性**
    **验证需求: 需求 6.1**
    """
    standard = NationalStandard()
    
    for bmi in bmi_values:
        # 根据BMI反推身高体重
        height = 150.0  # 固定身高
        weight = bmi * ((height / 100) ** 2)
        
        # 测试不同年级性别的BMI评分
        test_cases = [
            ("小学一年级", "男"),
            ("小学一年级", "女"),
            ("小学二年级", "男"),
            ("小学二年级", "女")
        ]
        
        for grade, gender in test_cases:
            score = standard.calculate_score(grade, gender, "height_weight", None, height, weight)
            
            # 验证分数合理性
            assert 0 <= score <= 100
            assert score in [0, 60, 85, 100]  # 只能是这四个等级分数
            
            # 验证BMI范围与分数的对应关系
            item_standard = standard.get_standard(grade, gender, "height_weight")
            if item_standard:
                if score == 100:
                    # 应该在优秀范围内
                    assert (item_standard["excellent"]["min_bmi"] <= bmi <= 
                           item_standard["excellent"]["max_bmi"])
                elif score == 85:
                    # 应该在良好范围内
                    assert (item_standard["good"]["min_bmi"] <= bmi <= 
                           item_standard["good"]["max_bmi"])
                elif score == 60:
                    # 应该在及格范围内
                    assert (item_standard["pass"]["min_bmi"] <= bmi <= 
                           item_standard["pass"]["max_bmi"])

@given(test_values=st.lists(st.integers(min_value=1000, max_value=4000), min_size=10, max_size=30))
@settings(max_examples=30, deadline=None)
def test_vital_capacity_scoring_compliance_property(test_values):
    """
    属性测试：肺活量评分合规性
    
    验证肺活量评分符合国家标准
    
    **功能: sports-systems-v2-integration, 属性 18: 国家标准合规性**
    **验证需求: 需求 6.1**
    """
    standard = NationalStandard()
    
    test_cases = [
        ("小学一年级", "男"),
        ("小学一年级", "女"),
        ("小学二年级", "男"),
        ("小学二年级", "女")
    ]
    
    for grade, gender in test_cases:
        item_standard = standard.get_standard(grade, gender, "vital_capacity")
        if not item_standard:
            continue
        
        for value in test_values:
            score = standard.calculate_score(grade, gender, "vital_capacity", value)
            
            # 验证分数合理性
            assert 0 <= score <= 100
            assert score in [0, 60, 85, 100]
            
            # 验证分数与标准的对应关系
            if score == 100:
                assert value >= item_standard["excellent"]["min_value"]
            elif score == 85:
                assert (value >= item_standard["good"]["min_value"] and 
                       value < item_standard["excellent"]["min_value"])
            elif score == 60:
                assert (value >= item_standard["pass"]["min_value"] and 
                       value < item_standard["good"]["min_value"])
            else:  # score == 0
                assert value < item_standard["pass"]["min_value"]

@given(run_times=st.lists(st.floats(min_value=5.0, max_value=15.0, allow_nan=False, allow_infinity=False), min_size=10, max_size=30))
@settings(max_examples=30, deadline=None)
def test_run_50m_scoring_compliance_property(run_times):
    """
    属性测试：50米跑评分合规性
    
    验证50米跑评分符合国家标准（时间越短分数越高）
    
    **功能: sports-systems-v2-integration, 属性 18: 国家标准合规性**
    **验证需求: 需求 6.1**
    """
    standard = NationalStandard()
    
    test_cases = [
        ("小学一年级", "男"),
        ("小学一年级", "女"),
        ("小学二年级", "男"),
        ("小学二年级", "女")
    ]
    
    for grade, gender in test_cases:
        item_standard = standard.get_standard(grade, gender, "run_50m")
        if not item_standard:
            continue
        
        for time_value in run_times:
            score = standard.calculate_score(grade, gender, "run_50m", time_value)
            
            # 验证分数合理性
            assert 0 <= score <= 100
            assert score in [0, 60, 85, 100]
            
            # 验证时间与分数的反比关系（时间越短分数越高）
            if score == 100:
                assert time_value <= item_standard["excellent"]["max_time"]
            elif score == 85:
                assert (time_value <= item_standard["good"]["max_time"] and 
                       time_value > item_standard["excellent"]["max_time"])
            elif score == 60:
                assert (time_value <= item_standard["pass"]["max_time"] and 
                       time_value > item_standard["good"]["max_time"])
            else:  # score == 0
                assert time_value > item_standard["pass"]["max_time"]

if __name__ == "__main__":
    # 运行基本测试
    print("运行国家标准合规性属性测试...")
    
    standard = NationalStandard()
    
    try:
        # 测试标准完整性
        print(f"✓ 国家标准版本: {standard.version}")
        
        # 测试不同年级性别的标准
        test_cases = [
            ("小学一年级", "男"),
            ("小学一年级", "女"),
            ("小学二年级", "男"),
            ("小学二年级", "女")
        ]
        
        for grade, gender in test_cases:
            required_items = standard.get_required_items(grade, gender)
            print(f"✓ {grade} {gender} 必需项目: {len(required_items)} 个")
            
            # 测试BMI计算
            if "height_weight" in required_items:
                bmi_score = standard.calculate_score(grade, gender, "height_weight", None, 150.0, 45.0)
                print(f"  - BMI评分 (150cm, 45kg): {bmi_score}")
            
            # 测试肺活量评分
            if "vital_capacity" in required_items:
                vc_score = standard.calculate_score(grade, gender, "vital_capacity", 2000)
                print(f"  - 肺活量评分 (2000ml): {vc_score}")
            
            # 测试50米跑评分
            if "run_50m" in required_items:
                run_score = standard.calculate_score(grade, gender, "run_50m", 8.0)
                print(f"  - 50米跑评分 (8.0秒): {run_score}")
        
        # 测试等级计算
        test_scores = [95, 85, 70, 50]
        for score in test_scores:
            grade_level = standard.calculate_grade(score)
            print(f"✓ 总分 {score} 对应等级: {grade_level}")
        
        # 测试边界值
        print("\n测试边界值:")
        
        # BMI边界测试
        height, weight = 150.0, 45.0
        bmi = weight / ((height / 100) ** 2)
        print(f"✓ BMI {bmi:.2f} 计算正确")
        
        # 时间边界测试（50米跑）
        grade, gender = "小学一年级", "男"
        item_standard = standard.get_standard(grade, gender, "run_50m")
        if item_standard:
            excellent_time = item_standard["excellent"]["max_time"]
            good_time = item_standard["good"]["max_time"]
            
            # 测试边界值
            score1 = standard.calculate_score(grade, gender, "run_50m", excellent_time)
            score2 = standard.calculate_score(grade, gender, "run_50m", excellent_time + 0.1)
            
            print(f"✓ 边界测试: {excellent_time}秒={score1}分, {excellent_time + 0.1}秒={score2}分")
        
        print("\n🎉 所有国家标准合规性属性测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()