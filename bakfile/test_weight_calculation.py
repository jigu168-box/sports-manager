#!/usr/bin/env python3
"""
测试权重计算是否正确
"""
from item_weights_config import get_item_weights

print("=== 测试权重计算 ===\n")

# 测试案例：小学一年级男生
print("案例1：小学一年级男生")
print("-" * 50)

# 测试成绩
scores = {
    'bmi': 80,
    'vital_capacity': 100,
    'run_50m': 60,
    'sit_and_reach': 90,
    'skip_rope': 85
}

# 获取权重
weights = get_item_weights('一年级', 'male')

print("测试成绩:")
for item, score in scores.items():
    weight = weights.get(item, 0)
    print(f"  {item}: {score}分 (权重{weight*100}%)")

# 错误计算（简单平均）
simple_avg = sum(scores.values()) / len(scores)
print(f"\n❌ 简单平均: {simple_avg:.1f}分")

# 正确计算（加权平均）
weighted_sum = sum(scores[item] * weights.get(item, 0) for item in scores)
print(f"✅ 加权平均: {weighted_sum:.1f}分")

print(f"\n差异: {abs(simple_avg - weighted_sum):.1f}分")

# 测试案例2：权重影响明显的情况
print("\n\n案例2：权重影响明显的情况")
print("-" * 50)

scores2 = {
    'bmi': 100,
    'vital_capacity': 100,
    'run_50m': 50,
    'sit_and_reach': 50,  # 权重最高30%，但得分最低
    'skip_rope': 100
}

print("测试成绩:")
for item, score in scores2.items():
    weight = weights.get(item, 0)
    print(f"  {item}: {score}分 (权重{weight*100}%)")

simple_avg2 = sum(scores2.values()) / len(scores2)
weighted_sum2 = sum(scores2[item] * weights.get(item, 0) for item in scores2)

print(f"\n❌ 简单平均: {simple_avg2:.1f}分")
print(f"✅ 加权平均: {weighted_sum2:.1f}分")
print(f"\n差异: {abs(simple_avg2 - weighted_sum2):.1f}分")

print("\n说明: 坐位体前屈权重最高(30%)但得分最低(50分)，")
print("      所以加权平均比简单平均低5分。")

# 测试案例3：初中男生
print("\n\n案例3：初中一年级男生")
print("-" * 50)

scores3 = {
    'bmi': 85,
    'vital_capacity': 90,
    'run_50m': 75,
    'sit_and_reach': 80,
    'standing_long_jump': 70,
    'pull_up': 65,
    'run_1000m': 80
}

weights3 = get_item_weights('初一', 'male')

print("测试成绩:")
for item, score in scores3.items():
    weight = weights3.get(item, 0)
    print(f"  {item}: {score}分 (权重{weight*100}%)")

simple_avg3 = sum(scores3.values()) / len(scores3)
weighted_sum3 = sum(scores3[item] * weights3.get(item, 0) for item in scores3)

print(f"\n❌ 简单平均: {simple_avg3:.1f}分")
print(f"✅ 加权平均: {weighted_sum3:.1f}分")
print(f"\n差异: {abs(simple_avg3 - weighted_sum3):.1f}分")

print("\n=== 结论 ===")
print("权重计算会影响最终成绩，特别是当：")
print("1. 高权重项目得分低")
print("2. 低权重项目得分高")
print("差异可达5分以上，可能影响等级评定！")
