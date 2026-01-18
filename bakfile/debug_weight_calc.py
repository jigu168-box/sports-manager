#!/usr/bin/env python3
"""
调试权重计算
"""
from item_weights_config import get_item_weights

# 王哈图的数据
grade = '五年级'
gender = 'male'

item_scores = {
    'bmi': 70,
    'vital_capacity': 80,
    'run_50m': 20,
    'sit_and_reach': 90,
    'skip_rope': 80
}

# 获取权重
weights = get_item_weights(grade, gender)

print("=== 调试权重计算 ===\n")
print(f"年级: {grade}")
print(f"性别: {gender}")
print(f"\n权重配置: {weights}")
print(f"\n各项得分: {item_scores}")

# 计算
weighted_sum = 0
total_weight = 0

print(f"\n计算过程:")
for item_code, score in item_scores.items():
    weight = weights.get(item_code, 0)
    if weight > 0:
        contribution = score * weight
        weighted_sum += contribution
        total_weight += weight
        print(f"  {item_code}: {score} × {weight} = {contribution}")

print(f"\n加权和: {weighted_sum}")
print(f"权重总和: {total_weight}")

# 方法1：直接使用加权和（错误）
method1 = weighted_sum
print(f"\n方法1（错误）: {method1}")

# 方法2：归一化（正确）
method2 = weighted_sum / total_weight if total_weight > 0 else 0
print(f"方法2（正确）: {method2:.1f}")

# 验证
print(f"\n验证:")
print(f"  如果所有项目都测了，权重和应该是1.0")
print(f"  当前权重和: {total_weight}")
print(f"  缺测项目权重: {1.0 - total_weight}")
print(f"  归一化因子: {1.0 / total_weight if total_weight > 0 else 0:.2f}")
