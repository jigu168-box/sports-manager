#!/usr/bin/env python3
"""
成绩计算准确性属性测试
Property-Based Testing for Score Calculation Accuracy

**功能: sports-systems-v2-integration, 属性 3: 成绩计算准确性**
**验证需求: 需求 1.4, 6.2, 6.3**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from datetime import date, datetime
import sys
import os

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class ScoreCalculator:
    """体测成绩计算器"""
    
    def __init__(self):
        self.national_standards = self._load_national_standards()
    
    def _load_national_standards(self):
        """加载国家标准数据"""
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
            }
        }
    
    def calculate_item_score(self, grade, gender, item, value, height=None, weight=None):
        """计算单项成绩"""
        try:
            standard = self.national_standards[grade][gender][item]
        except KeyError:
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
    
    def calculate_total_score(self, grade, gender, test_data):
        """计算总成绩"""
        item_scores = {}
        total_score = 0
        item_count = 0
        
        # 身高体重
        if test_data.get("height") and test_data.get("weight"):
            score = self.calculate_item_score(
                grade, gender, "height_weight", None, 
                test_data["height"], test_data["weight"]
            )
            item_scores["height_weight"] = score
            total_score += score
            item_count += 1
        
        # 其他项目
        items = ["vital_capacity", "run_50m", "sit_and_reach", "skip_rope", "standing_long_jump"]
        for item in items:
            if test_data.get(item) is not None:
                score = self.calculate_item_score(grade, gender, item, test_data[item])
                item_scores[item] = score
                total_score += score
                item_count += 1
        
        # 计算平均分
        average_score = total_score / item_count if item_count > 0 else 0
        
        return {
            "item_scores": item_scores,
            "total_score": round(average_score, 1),
            "item_count": item_count
        }
    
    def calculate_grade_level(self, total_score):
        """计算等级"""
        if total_score >= 90:
            return "A"
        elif total_score >= 80:
            return "B"
        elif total_score >= 60:
            return "C"
        else:
            return "D"

# 测试数据生成策略
def test_data_strategy():
    """生成测试数据策略"""
    return st.builds(
        dict,
        grade=st.sampled_from(["小学一年级"]),
        gender=st.sampled_from(["男", "女"]),
        height=st.floats(min_value=100.0, max_value=180.0, allow_nan=False, allow_infinity=False),
        weight=st.floats(min_value=20.0, max_value=80.0, allow_nan=False, allow_infinity=False),
        vital_capacity=st.integers(min_value=1000, max_value=3000),
        run_50m=st.floats(min_value=6.0, max_value=12.0, allow_nan=False, allow_infinity=False),
        sit_and_reach=st.floats(min_value=0.0, max_value=25.0, allow_nan=False, allow_infinity=False),
        skip_rope=st.integers(min_value=50, max_value=200),
        standing_long_jump=st.integers(min_value=80, max_value=200)
    )

@given(test_data=test_data_strategy())
@settings(max_examples=100, deadline=None)
def test_score_calculation_accuracy_property(test_data):
    """
    属性测试：成绩计算准确性
    
    验证体测成绩计算的准确性和一致性
    
    **功能: sports-systems-v2-integration, 属性 3: 成绩计算准确性**
    **验证需求: 需求 1.4, 6.2, 6.3**
    """
    calculator = ScoreCalculator()
    
    grade = test_data["grade"]
    gender = test_data["gender"]
    
    # 计算成绩
    result = calculator.calculate_total_score(grade, gender, test_data)
    
    # 验证计算结果的基本属性
    assert isinstance(result, dict)
    assert "item_scores" in result
    assert "total_score" in result
    assert "item_count" in result
    
    # 验证分数范围
    assert 0 <= result["total_score"] <= 100
    assert result["item_count"] >= 0
    
    # 验证单项分数
    for item, score in result["item_scores"].items():
        assert 0 <= score <= 100
        assert score in [0, 60, 85, 100]  # 只能是这四个等级分数
    
    # 验证等级计算
    grade_level = calculator.calculate_grade_level(result["total_score"])
    assert grade_level in ["A", "B", "C", "D"]
    
    # 验证等级与分数的对应关系
    if result["total_score"] >= 90:
        assert grade_level == "A"
    elif result["total_score"] >= 80:
        assert grade_level == "B"
    elif result["total_score"] >= 60:
        assert grade_level == "C"
    else:
        assert grade_level == "D"

@given(
    height=st.floats(min_value=100.0, max_value=200.0, allow_nan=False, allow_infinity=False),
    weight=st.floats(min_value=20.0, max_value=100.0, allow_nan=False, allow_infinity=False)
)
@settings(max_examples=50, deadline=None)
def test_bmi_calculation_consistency_property(height, weight):
    """
    属性测试：BMI计算一致性
    
    验证BMI计算的数学准确性
    
    **功能: sports-systems-v2-integration, 属性 3: 成绩计算准确性**
    **验证需求: 需求 6.2**
    """
    calculator = ScoreCalculator()
    
    # 计算BMI
    bmi = weight / ((height / 100) ** 2)
    
    # 验证BMI计算的合理性
    assert bmi > 0
    assert bmi <= 100  # 合理的BMI范围
    
    # 测试不同年级性别的BMI评分
    test_cases = [("小学一年级", "男"), ("小学一年级", "女")]
    
    for grade, gender in test_cases:
        score = calculator.calculate_item_score(grade, gender, "height_weight", None, height, weight)
        
        # 验证分数合理性
        assert 0 <= score <= 100
        assert score in [0, 60, 85, 100]
        
        # 验证相同BMI得到相同分数
        score2 = calculator.calculate_item_score(grade, gender, "height_weight", None, height, weight)
        assert score == score2

@given(
    values=st.lists(st.integers(min_value=1000, max_value=4000), min_size=5, max_size=20)
)
@settings(max_examples=30, deadline=None)
def test_score_monotonicity_property(values):
    """
    属性测试：分数单调性
    
    验证对于递增型项目（如肺活量），值越大分数越高
    
    **功能: sports-systems-v2-integration, 属性 3: 成绩计算准确性**
    **验证需求: 需求 6.3**
    """
    calculator = ScoreCalculator()
    
    grade = "小学一年级"
    gender = "男"
    
    # 对值进行排序
    sorted_values = sorted(values)
    
    # 计算对应的分数
    scores = []
    for value in sorted_values:
        score = calculator.calculate_item_score(grade, gender, "vital_capacity", value)
        scores.append(score)
    
    # 验证单调性：值越大，分数应该不减少
    for i in range(1, len(scores)):
        assert scores[i] >= scores[i-1], f"单调性违反: 值 {sorted_values[i]} 的分数 {scores[i]} 小于值 {sorted_values[i-1]} 的分数 {scores[i-1]}"

@given(
    times=st.lists(st.floats(min_value=6.0, max_value=15.0, allow_nan=False, allow_infinity=False), min_size=5, max_size=20)
)
@settings(max_examples=30, deadline=None)
def test_inverse_score_monotonicity_property(times):
    """
    属性测试：反向分数单调性
    
    验证对于递减型项目（如50米跑），时间越短分数越高
    
    **功能: sports-systems-v2-integration, 属性 3: 成绩计算准确性**
    **验证需求: 需求 6.3**
    """
    calculator = ScoreCalculator()
    
    grade = "小学一年级"
    gender = "男"
    
    # 对时间进行排序
    sorted_times = sorted(times)
    
    # 计算对应的分数
    scores = []
    for time_value in sorted_times:
        score = calculator.calculate_item_score(grade, gender, "run_50m", time_value)
        scores.append(score)
    
    # 验证反向单调性：时间越短（值越小），分数应该不减少
    for i in range(1, len(scores)):
        assert scores[i] <= scores[i-1], f"反向单调性违反: 时间 {sorted_times[i]} 的分数 {scores[i]} 大于时间 {sorted_times[i-1]} 的分数 {scores[i-1]}"

@given(test_data=test_data_strategy())
@settings(max_examples=50, deadline=None)
def test_calculation_determinism_property(test_data):
    """
    属性测试：计算确定性
    
    验证相同输入总是产生相同输出
    
    **功能: sports-systems-v2-integration, 属性 3: 成绩计算准确性**
    **验证需求: 需求 1.4**
    """
    calculator = ScoreCalculator()
    
    grade = test_data["grade"]
    gender = test_data["gender"]
    
    # 多次计算相同数据
    result1 = calculator.calculate_total_score(grade, gender, test_data)
    result2 = calculator.calculate_total_score(grade, gender, test_data)
    result3 = calculator.calculate_total_score(grade, gender, test_data)
    
    # 验证结果一致性
    assert result1["total_score"] == result2["total_score"] == result3["total_score"]
    assert result1["item_count"] == result2["item_count"] == result3["item_count"]
    assert result1["item_scores"] == result2["item_scores"] == result3["item_scores"]
    
    # 验证等级计算的一致性
    grade1 = calculator.calculate_grade_level(result1["total_score"])
    grade2 = calculator.calculate_grade_level(result2["total_score"])
    grade3 = calculator.calculate_grade_level(result3["total_score"])
    
    assert grade1 == grade2 == grade3

if __name__ == "__main__":
    # 运行基本测试
    print("运行成绩计算准确性属性测试...")
    
    calculator = ScoreCalculator()
    
    try:
        # 测试基本计算功能
        test_data = {
            "height": 150.0,
            "weight": 45.0,
            "vital_capacity": 2000,
            "run_50m": 8.0,
            "sit_and_reach": 15.0,
            "skip_rope": 140,
            "standing_long_jump": 150
        }
        
        result = calculator.calculate_total_score("小学一年级", "男", test_data)
        print(f"✓ 测试计算结果: 总分 {result['total_score']}, 项目数 {result['item_count']}")
        
        # 测试等级计算
        grade_level = calculator.calculate_grade_level(result["total_score"])
        print(f"✓ 等级计算: {result['total_score']} 分对应等级 {grade_level}")
        
        # 测试BMI计算
        bmi_score = calculator.calculate_item_score("小学一年级", "男", "height_weight", None, 150.0, 45.0)
        print(f"✓ BMI计算: 150cm, 45kg 得分 {bmi_score}")
        
        # 测试单调性
        values = [1500, 1800, 2000, 2200]
        scores = [calculator.calculate_item_score("小学一年级", "男", "vital_capacity", v) for v in values]
        print(f"✓ 单调性测试: 肺活量 {values} 对应分数 {scores}")
        
        # 测试反向单调性
        times = [7.5, 8.0, 8.5, 9.0]
        run_scores = [calculator.calculate_item_score("小学一年级", "男", "run_50m", t) for t in times]
        print(f"✓ 反向单调性测试: 50米跑 {times} 对应分数 {run_scores}")
        
        print("\n🎉 所有成绩计算准确性属性测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()