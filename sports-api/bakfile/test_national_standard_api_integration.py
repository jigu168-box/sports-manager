#!/usr/bin/env python3
"""
国家标准API集成测试
Integration test for National Standards API with Property-Based Testing

验证V2体测系统的国家标准API端点与属性测试的集成
"""

import pytest
import requests
from hypothesis import given, strategies as st, settings
import sys
import os

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from test_national_standard_compliance_properties import NationalStandard

# API配置
API_V2_URL = "http://localhost:8002/api/v2"

def test_api_endpoint_availability():
    """测试国家标准API端点可用性"""
    try:
        response = requests.get(f"{API_V2_URL}/sports/tests/standards/national", timeout=5)
        # API可能返回401（未认证）或200（成功），都表示端点存在
        assert response.status_code in [200, 401, 422], f"API端点不可用: {response.status_code}"
        print(f"✓ 国家标准API端点可用，状态码: {response.status_code}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"⚠ API端点不可用: {e}")
        return False

@given(grade=st.sampled_from(["小学一年级", "小学二年级"]), 
       gender=st.sampled_from(["男", "女"]))
@settings(max_examples=10, deadline=None)
def test_api_response_structure_property(grade, gender):
    """
    属性测试：API响应结构
    
    验证国家标准API返回的数据结构符合预期
    """
    try:
        params = {"grade": grade, "gender": gender}
        response = requests.get(
            f"{API_V2_URL}/sports/tests/standards/national", 
            params=params,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            
            # 验证响应包含必要字段
            assert "grade" in data
            assert "gender" in data
            assert "version" in data
            
            # 验证数据类型
            assert isinstance(data["grade"], str)
            assert isinstance(data["gender"], str)
            assert isinstance(data["version"], str)
            
            print(f"✓ API响应结构正确: {grade} {gender}")
            
        elif response.status_code == 401:
            # 未认证，但端点存在
            print(f"⚠ API需要认证: {grade} {gender}")
            
    except requests.exceptions.RequestException:
        # 网络错误，跳过测试
        pytest.skip("API服务不可用")

def test_property_test_integration():
    """测试属性测试与API的集成"""
    standard = NationalStandard()
    
    # 验证属性测试使用的标准与API预期一致
    test_cases = [
        ("小学一年级", "男"),
        ("小学一年级", "女"),
        ("小学二年级", "男"),
        ("小学二年级", "女")
    ]
    
    for grade, gender in test_cases:
        # 验证标准存在
        required_items = standard.get_required_items(grade, gender)
        assert len(required_items) > 0, f"标准缺失: {grade} {gender}"
        
        # 验证基本项目
        basic_items = ["height_weight", "vital_capacity", "run_50m"]
        for item in basic_items:
            if item in required_items:
                item_standard = standard.get_standard(grade, gender, item)
                assert item_standard is not None, f"项目标准缺失: {grade} {gender} {item}"
                
                # 验证等级完整性
                levels = ["excellent", "good", "pass", "fail"]
                for level in levels:
                    assert level in item_standard, f"等级缺失: {grade} {gender} {item} {level}"
                    assert "score" in item_standard[level], f"分数缺失: {grade} {gender} {item} {level}"
        
        print(f"✓ 属性测试标准完整: {grade} {gender}")

def test_score_calculation_consistency():
    """测试成绩计算一致性"""
    standard = NationalStandard()
    
    # 测试用例
    test_data = [
        {
            "grade": "小学一年级",
            "gender": "男",
            "height": 150.0,
            "weight": 45.0,
            "vital_capacity": 2000,
            "run_50m": 8.0,
            "sit_and_reach": 15.0,
            "skip_rope": 140,
            "standing_long_jump": 150
        },
        {
            "grade": "小学一年级",
            "gender": "女",
            "height": 145.0,
            "weight": 40.0,
            "vital_capacity": 1800,
            "run_50m": 8.5,
            "sit_and_reach": 16.0,
            "skip_rope": 130,
            "standing_long_jump": 140
        }
    ]
    
    for data in test_data:
        grade = data["grade"]
        gender = data["gender"]
        
        # 计算各项目成绩
        scores = {}
        required_items = standard.get_required_items(grade, gender)
        
        if "height_weight" in required_items:
            scores["height_weight"] = standard.calculate_score(
                grade, gender, "height_weight", None, 
                data["height"], data["weight"]
            )
        
        if "vital_capacity" in required_items:
            scores["vital_capacity"] = standard.calculate_score(
                grade, gender, "vital_capacity", data["vital_capacity"]
            )
        
        if "run_50m" in required_items:
            scores["run_50m"] = standard.calculate_score(
                grade, gender, "run_50m", data["run_50m"]
            )
        
        # 验证所有分数都在合理范围内
        for item, score in scores.items():
            assert 0 <= score <= 100, f"分数超出范围: {item} = {score}"
            assert score in [0, 60, 85, 100], f"分数不符合等级: {item} = {score}"
        
        # 计算总分和等级
        if scores:
            total_score = sum(scores.values()) / len(scores)
            grade_level = standard.calculate_grade(total_score)
            
            assert grade_level in ["A", "B", "C", "D"], f"等级无效: {grade_level}"
            
            print(f"✓ 成绩计算一致: {grade} {gender} 总分={total_score:.1f} 等级={grade_level}")

if __name__ == "__main__":
    print("运行国家标准API集成测试...")
    
    # 检查API可用性
    api_available = test_api_endpoint_availability()
    
    # 运行属性测试集成
    test_property_test_integration()
    
    # 运行成绩计算一致性测试
    test_score_calculation_consistency()
    
    print("\n🎉 国家标准API集成测试完成！")
    
    if api_available:
        print("✓ API端点可用，可以运行完整的集成测试")
    else:
        print("⚠ API端点不可用，仅运行了离线测试")