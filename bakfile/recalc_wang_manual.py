#!/usr/bin/env python3
"""
手动计算王哈图的标准分
"""

print("=== 王哈图成绩计算 ===\n")

# 单项得分
scores = {
    'BMI': 80,  # 24.0在21.5~24.1范围，得80分
    '肺活量': 80,
    '50米跑': 20,
    '坐位体前屈': 90,
    '跳绳': 80
}

# 权重（五年级）
weights = {
    'BMI': 0.15,
    '肺活量': 0.15,
    '50米跑': 0.20,
    '坐位体前屈': 0.10,
    '跳绳': 0.10
}

print("单项得分:")
for item, score in scores.items():
    weight = weights[item]
    contribution = score * weight
    print(f"  {item}: {score}分 × {weight} = {contribution:.2f}")

weighted_sum = sum(scores[item] * weights[item] for item in scores)
total_weight = sum(weights.values())

print(f"\n加权和: {weighted_sum:.2f}")
print(f"权重总和: {total_weight:.2f}")
print(f"标准分: {weighted_sum:.2f} / {total_weight:.2f} = {weighted_sum/total_weight:.1f}")
