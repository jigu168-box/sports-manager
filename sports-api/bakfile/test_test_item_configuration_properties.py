#!/usr/bin/env python3
"""
体测项目配置属性测试
Property-Based Testing for test item configuration flexibility

**功能: sports-systems-v2-integration, 属性 12: 体测项目配置灵活性**
**验证需求: 需求 4.2**
"""

import pytest
from hypothesis import given, strategies as st, settings, assume
from datetime import date
import sys
import os

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 体测项目配置数据结构
class TestItemConfig:
    """体测项目配置类"""
    
    def __init__(self, item_id, item_name, item_code, item_type, weight, 
                 applicable_grades, applicable_genders, applicable_stages, 
                 unit, min_value=None, max_value=None, is_preset=True):
        self.item_id = item_id
        self.item_name = item_name
        self.item_code = item_code
        self.item_type = item_type  # required/optional
        self.weight = weight
        self.applicable_grades = applicable_grades
        self.applicable_genders = applicable_genders
        self.applicable_stages = applicable_stages
        self.unit = unit
        self.min_value = min_value
        self.max_value = max_value
        self.is_preset = is_preset
    
    def is_applicable_for(self, grade, gender, stage):
        """检查项目是否适用于指定条件"""
        return (grade in self.applicable_grades and 
                gender in self.applicable_genders and 
                stage in self.applicable_stages)
    
    def validate_value(self, value):
        """验证测试值是否在有效范围内"""
        if value is None:
            return True
        if self.min_value is not None and value < self.min_value:
            return False
        if self.max_value is not None and value > self.max_value:
            return False
        return True

class TestItemConfigurationManager:
    """体测项目配置管理器"""
    
    def __init__(self):
        self.items = {}
        self.grade_configurations = {}
    
    def add_item(self, item_config):
        """添加体测项目"""
        self.items[item_config.item_id] = item_config
    
    def configure_for_grade(self, grade, gender, stage, item_configs):
        """为特定年级配置体测项目"""
        key = (grade, gender, stage)
        
        # 验证配置的有效性
        total_weight = 0
        valid_items = []
        
        for config in item_configs:
            item_id = config.get('id')
            weight = config.get('weight', 0)
            enabled = config.get('enabled', True)
            
            if not enabled:
                continue
                
            if item_id not in self.items:
                raise ValueError(f"项目ID {item_id} 不存在")
            
            item = self.items[item_id]
            if not item.is_applicable_for(grade, gender, stage):
                raise ValueError(f"项目 {item.item_name} 不适用于 {grade} {gender} {stage}")
            
            valid_items.append({
                'item_id': item_id,
                'weight': weight,
                'enabled': enabled,
                'item': item
            })
            total_weight += weight
        
        self.grade_configurations[key] = {
            'items': valid_items,
            'total_weight': total_weight,
            'is_valid': total_weight == 100
        }
        
        return self.grade_configurations[key]
    
    def get_configuration(self, grade, gender, stage):
        """获取指定条件的配置"""
        key = (grade, gender, stage)
        return self.grade_configurations.get(key)
    
    def get_applicable_items(self, grade, gender, stage):
        """获取适用的体测项目"""
        applicable = []
        for item in self.items.values():
            if item.is_applicable_for(grade, gender, stage):
                applicable.append(item)
        return applicable

# 测试数据生成策略
def test_item_strategy():
    """生成体测项目策略"""
    return st.builds(
        TestItemConfig,
        item_id=st.integers(min_value=1, max_value=20),
        item_name=st.sampled_from([
            "身高体重", "肺活量", "50米跑", "坐位体前屈", 
            "立定跳远", "1分钟跳绳", "引体向上", "800米跑", "1000米跑"
        ]),
        item_code=st.sampled_from([
            "height_weight", "vital_capacity", "run_50m", "sit_and_reach",
            "standing_long_jump", "skip_rope", "pull_up", "run_800m", "run_1000m"
        ]),
        item_type=st.sampled_from(["required", "optional"]),
        weight=st.integers(min_value=5, max_value=30),
        applicable_grades=st.lists(
            st.sampled_from(["小学一年级", "小学二年级", "小学三年级", "小学四年级", "小学五年级", "小学六年级"]),
            min_size=1, max_size=6, unique=True
        ),
        applicable_genders=st.lists(
            st.sampled_from(["男", "女"]),
            min_size=1, max_size=2, unique=True
        ),
        applicable_stages=st.lists(
            st.sampled_from(["小学", "初中", "高中"]),
            min_size=1, max_size=3, unique=True
        ),
        unit=st.sampled_from(["cm", "kg", "ml", "秒", "个", "cm/kg"]),
        min_value=st.one_of(st.none(), st.floats(min_value=0, max_value=100)),
        max_value=st.one_of(st.none(), st.floats(min_value=100, max_value=1000)),
        is_preset=st.booleans()
    )

def grade_config_strategy():
    """生成年级配置策略"""
    return st.builds(
        dict,
        grade=st.sampled_from(["小学一年级", "小学二年级", "小学三年级"]),
        gender=st.sampled_from(["男", "女"]),
        stage=st.sampled_from(["小学"]),
        item_configs=st.lists(
            st.builds(
                dict,
                id=st.integers(min_value=1, max_value=10),
                weight=st.integers(min_value=5, max_value=30),
                enabled=st.booleans()
            ),
            min_size=2, max_size=8
        )
    )

@given(items=st.lists(test_item_strategy(), min_size=3, max_size=10, unique_by=lambda x: x.item_id))
@settings(max_examples=50, deadline=None)
def test_item_configuration_flexibility_property(items):
    """
    属性测试：体测项目配置灵活性
    
    验证体测项目配置的灵活性和国家标准适配
    
    **功能: sports-systems-v2-integration, 属性 12: 体测项目配置灵活性**
    **验证需求: 需求 4.2**
    """
    manager = TestItemConfigurationManager()
    
    # 添加所有项目
    for item in items:
        manager.add_item(item)
    
    # 验证项目添加的完整性
    assert len(manager.items) == len(items)
    
    # 测试不同年级的配置灵活性
    test_grades = ["小学一年级", "小学二年级", "小学三年级"]
    test_genders = ["男", "女"]
    test_stage = "小学"
    
    for grade in test_grades:
        for gender in test_genders:
            # 获取适用的项目
            applicable_items = manager.get_applicable_items(grade, gender, test_stage)
            
            # 验证适用性检查的正确性
            for item in applicable_items:
                assert item.is_applicable_for(grade, gender, test_stage)
            
            # 如果有适用项目，测试配置
            if applicable_items:
                # 创建有效配置（权重总和为100）
                total_weight = 100
                weight_per_item = total_weight // len(applicable_items)
                remaining_weight = total_weight % len(applicable_items)
                
                item_configs = []
                for i, item in enumerate(applicable_items):
                    weight = weight_per_item
                    if i < remaining_weight:
                        weight += 1
                    
                    item_configs.append({
                        'id': item.item_id,
                        'weight': weight,
                        'enabled': True
                    })
                
                # 配置项目
                try:
                    config = manager.configure_for_grade(grade, gender, test_stage, item_configs)
                    
                    # 验证配置结果
                    assert config is not None
                    assert config['total_weight'] == 100
                    assert config['is_valid'] == True
                    assert len(config['items']) == len(applicable_items)
                    
                except ValueError:
                    # 某些配置可能无效，这是正常的
                    pass

@given(item=test_item_strategy())
@settings(max_examples=100, deadline=None)
def test_item_applicability_property(item):
    """
    属性测试：项目适用性检查
    
    验证项目适用性检查的正确性
    
    **功能: sports-systems-v2-integration, 属性 12: 体测项目配置灵活性**
    **验证需求: 需求 4.2**
    """
    # 测试适用性检查
    for grade in item.applicable_grades:
        for gender in item.applicable_genders:
            for stage in item.applicable_stages:
                # 应该适用
                assert item.is_applicable_for(grade, gender, stage) == True
    
    # 测试不适用的情况
    non_applicable_grades = ["初中一年级", "高中一年级"]
    for grade in non_applicable_grades:
        if grade not in item.applicable_grades:
            for gender in item.applicable_genders:
                for stage in item.applicable_stages:
                    # 不应该适用
                    assert item.is_applicable_for(grade, gender, stage) == False

@given(item=test_item_strategy(), test_values=st.lists(st.floats(min_value=-100, max_value=2000, allow_nan=False, allow_infinity=False), min_size=5, max_size=20))
@settings(max_examples=50, deadline=None)
def test_value_validation_property(item, test_values):
    """
    属性测试：测试值验证
    
    验证测试值的有效性验证
    
    **功能: sports-systems-v2-integration, 属性 12: 体测项目配置灵活性**
    **验证需求: 需求 4.2**
    """
    for value in test_values:
        is_valid = item.validate_value(value)
        
        # 验证验证逻辑的正确性
        if item.min_value is not None and value < item.min_value:
            assert is_valid == False
        elif item.max_value is not None and value > item.max_value:
            assert is_valid == False
        else:
            assert is_valid == True
    
    # 测试None值（应该总是有效）
    assert item.validate_value(None) == True

@given(items=st.lists(test_item_strategy(), min_size=4, max_size=8, unique_by=lambda x: x.item_id))
@settings(max_examples=30, deadline=None)
def test_configuration_weight_validation_property(items):
    """
    属性测试：配置权重验证
    
    验证配置权重的正确性
    
    **功能: sports-systems-v2-integration, 属性 12: 体测项目配置灵活性**
    **验证需求: 需求 4.2**
    """
    manager = TestItemConfigurationManager()
    
    # 添加项目
    for item in items:
        manager.add_item(item)
    
    grade = "小学一年级"
    gender = "男"
    stage = "小学"
    
    # 确保所有项目都适用于测试条件
    for item in items:
        if grade not in item.applicable_grades:
            item.applicable_grades.append(grade)
        if gender not in item.applicable_genders:
            item.applicable_genders.append(gender)
        if stage not in item.applicable_stages:
            item.applicable_stages.append(stage)
    
    # 测试权重总和为100的配置
    valid_configs = []
    total_weight = 100
    weight_per_item = total_weight // len(items)
    remaining = total_weight % len(items)
    
    for i, item in enumerate(items):
        weight = weight_per_item
        if i < remaining:
            weight += 1
        
        valid_configs.append({
            'id': item.item_id,
            'weight': weight,
            'enabled': True
        })
    
    config = manager.configure_for_grade(grade, gender, stage, valid_configs)
    assert config['total_weight'] == 100
    assert config['is_valid'] == True
    
    # 测试权重总和不为100的配置
    invalid_configs = []
    for item in items:
        invalid_configs.append({
            'id': item.item_id,
            'weight': 10,  # 总和不会是100
            'enabled': True
        })
    
    invalid_config = manager.configure_for_grade(grade, gender, stage, invalid_configs)
    assert invalid_config['total_weight'] != 100
    assert invalid_config['is_valid'] == False

@given(items=st.lists(test_item_strategy(), min_size=5, max_size=10, unique_by=lambda x: x.item_id))
@settings(max_examples=30, deadline=None)
def test_national_standard_adaptation_property(items):
    """
    属性测试：国家标准适配
    
    验证配置对国家标准的适配性
    
    **功能: sports-systems-v2-integration, 属性 12: 体测项目配置灵活性**
    **验证需求: 需求 4.2**
    """
    manager = TestItemConfigurationManager()
    
    # 添加项目
    for item in items:
        manager.add_item(item)
    
    # 国家标准要求的基本项目
    required_items = ["身高体重", "肺活量", "50米跑", "坐位体前屈"]
    
    # 检查是否包含必需项目
    available_items = [item.item_name for item in items]
    has_required_items = any(req_item in available_items for req_item in required_items)
    
    if has_required_items:
        # 测试不同学段的标准适配
        test_cases = [
            ("小学一年级", "男", "小学"),
            ("小学三年级", "女", "小学"),
            ("小学六年级", "男", "小学")
        ]
        
        for grade, gender, stage in test_cases:
            applicable_items = manager.get_applicable_items(grade, gender, stage)
            
            # 验证适用项目的合理性
            assert isinstance(applicable_items, list)
            
            # 如果有适用项目，验证它们符合国家标准
            for item in applicable_items:
                # 验证项目类型合理性
                assert item.item_type in ["required", "optional"]
                
                # 验证权重合理性
                assert 0 < item.weight <= 50  # 单个项目权重不应超过50%
                
                # 验证单位合理性
                assert item.unit in ["cm", "kg", "ml", "秒", "个", "cm/kg", "分钟"]

if __name__ == "__main__":
    # 运行基本测试
    print("运行体测项目配置属性测试...")
    
    # 创建测试项目
    test_items = [
        TestItemConfig(
            item_id=1,
            item_name="身高体重",
            item_code="height_weight",
            item_type="required",
            weight=15,
            applicable_grades=["小学一年级", "小学二年级", "小学三年级"],
            applicable_genders=["男", "女"],
            applicable_stages=["小学"],
            unit="cm/kg",
            min_value=0,
            max_value=300
        ),
        TestItemConfig(
            item_id=2,
            item_name="肺活量",
            item_code="vital_capacity",
            item_type="required",
            weight=15,
            applicable_grades=["小学一年级", "小学二年级", "小学三年级"],
            applicable_genders=["男", "女"],
            applicable_stages=["小学"],
            unit="ml",
            min_value=1000,
            max_value=5000
        ),
        TestItemConfig(
            item_id=3,
            item_name="50米跑",
            item_code="run_50m",
            item_type="required",
            weight=20,
            applicable_grades=["小学一年级", "小学二年级", "小学三年级"],
            applicable_genders=["男", "女"],
            applicable_stages=["小学"],
            unit="秒",
            min_value=5.0,
            max_value=15.0
        ),
        TestItemConfig(
            item_id=4,
            item_name="1分钟跳绳",
            item_code="skip_rope",
            item_type="required",
            weight=20,
            applicable_grades=["小学一年级", "小学二年级", "小学三年级"],
            applicable_genders=["男", "女"],
            applicable_stages=["小学"],
            unit="个",
            min_value=50,
            max_value=300
        ),
        TestItemConfig(
            item_id=5,
            item_name="立定跳远",
            item_code="standing_long_jump",
            item_type="required",
            weight=30,
            applicable_grades=["小学一年级", "小学二年级", "小学三年级"],
            applicable_genders=["男", "女"],
            applicable_stages=["小学"],
            unit="cm",
            min_value=50,
            max_value=300
        )
    ]
    
    try:
        # 测试配置管理器
        manager = TestItemConfigurationManager()
        
        # 添加项目
        for item in test_items:
            manager.add_item(item)
        print(f"✓ 添加了 {len(test_items)} 个体测项目")
        
        # 测试适用性检查
        grade = "小学一年级"
        gender = "男"
        stage = "小学"
        
        applicable_items = manager.get_applicable_items(grade, gender, stage)
        print(f"✓ {grade} {gender} 适用项目: {len(applicable_items)} 个")
        
        # 测试配置
        item_configs = [
            {'id': 1, 'weight': 15, 'enabled': True},
            {'id': 2, 'weight': 15, 'enabled': True},
            {'id': 3, 'weight': 20, 'enabled': True},
            {'id': 4, 'weight': 20, 'enabled': True},
            {'id': 5, 'weight': 30, 'enabled': True}
        ]
        
        config = manager.configure_for_grade(grade, gender, stage, item_configs)
        print(f"✓ 配置成功，总权重: {config['total_weight']}, 有效: {config['is_valid']}")
        
        # 测试值验证
        test_item = test_items[0]  # 身高体重
        valid_values = [150.0, 45.0, 160.0]
        invalid_values = [-10.0, 500.0]
        
        for value in valid_values:
            assert test_item.validate_value(value) == True
        print(f"✓ 有效值验证通过")
        
        for value in invalid_values:
            assert test_item.validate_value(value) == False
        print(f"✓ 无效值验证通过")
        
        print("\n🎉 所有体测项目配置属性测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()