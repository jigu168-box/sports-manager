#!/usr/bin/env python3
"""
国家标准项目权重配置
根据《国家学生体质健康标准（2014年修订）》
"""

# 权重配置（按年级和性别）
ITEM_WEIGHTS = {
    # 小学1-2年级（5项）
    '小学一年级': {
        'bmi': 0.15,
        'vital_capacity': 0.15,
        'run_50m': 0.20,
        'sit_and_reach': 0.30,
        'skip_rope': 0.20
    },
    '小学二年级': {
        'bmi': 0.15,
        'vital_capacity': 0.15,
        'run_50m': 0.20,
        'sit_and_reach': 0.30,
        'skip_rope': 0.20
    },
    
    # 小学3-4年级（6项）
    '小学三年级': {
        'bmi': 0.15,
        'vital_capacity': 0.15,
        'run_50m': 0.20,
        'sit_and_reach': 0.20,
        'skip_rope': 0.20,
        'sit_up': 0.10
    },
    '小学四年级': {
        'bmi': 0.15,
        'vital_capacity': 0.15,
        'run_50m': 0.20,
        'sit_and_reach': 0.20,
        'skip_rope': 0.20,
        'sit_up': 0.10
    },
    
    # 小学5-6年级（7项）
    '小学五年级': {
        'bmi': 0.15,
        'vital_capacity': 0.15,
        'run_50m': 0.20,
        'sit_and_reach': 0.10,
        'skip_rope': 0.10,
        'sit_up': 0.20,
        'run_50m_8x': 0.10
    },
    '小学六年级': {
        'bmi': 0.15,
        'vital_capacity': 0.15,
        'run_50m': 0.20,
        'sit_and_reach': 0.10,
        'skip_rope': 0.10,
        'sit_up': 0.20,
        'run_50m_8x': 0.10
    },
    
    # 初中（7项）
    '初中一年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    '初中二年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    '初中三年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    
    # 高中（7项）
    '高中一年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    '高中二年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    '高中三年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    
    # 大学（7项）
    '大学一年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    '大学二年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    '大学三年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    },
    '大学四年级': {
        'male': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'pull_up': 0.10,
            'run_1000m': 0.20
        },
        'female': {
            'bmi': 0.15,
            'vital_capacity': 0.15,
            'run_50m': 0.20,
            'sit_and_reach': 0.10,
            'standing_long_jump': 0.10,
            'sit_up': 0.10,
            'run_800m': 0.20
        }
    }
}

def get_item_weights(grade, gender):
    """
    获取指定年级和性别的项目权重
    
    Args:
        grade: 年级（如'一年级'、'初一'等）
        gender: 性别（'male'或'female'）
    
    Returns:
        dict: 项目权重字典 {item_code: weight}
    """
    # 年级映射
    grade_mapping = {
        '一年级': '小学一年级',
        '二年级': '小学二年级',
        '三年级': '小学三年级',
        '四年级': '小学四年级',
        '五年级': '小学五年级',
        '六年级': '小学六年级',
        '初一': '初中一年级',
        '初二': '初中二年级',
        '初三': '初中三年级',
        '高一': '高中一年级',
        '高二': '高中二年级',
        '高三': '高中三年级',
        '大一': '大学一年级',
        '大二': '大学二年级',
        '大三': '大学三年级',
        '大四': '大学四年级'
    }
    
    full_grade = grade_mapping.get(grade, grade)
    
    if full_grade not in ITEM_WEIGHTS:
        return {}
    
    weights = ITEM_WEIGHTS[full_grade]
    
    # 小学1-6年级不区分性别
    if isinstance(weights, dict) and 'male' in weights:
        return weights.get(gender, {})
    else:
        return weights

if __name__ == '__main__':
    # 测试
    print("=== 权重配置测试 ===\n")
    
    # 测试小学一年级
    weights = get_item_weights('一年级', 'male')
    print("小学一年级权重:")
    total = 0
    for item, weight in weights.items():
        print(f"  {item}: {weight*100}%")
        total += weight
    print(f"  合计: {total*100}%\n")
    
    # 测试初中一年级男生
    weights = get_item_weights('初一', 'male')
    print("初中一年级男生权重:")
    total = 0
    for item, weight in weights.items():
        print(f"  {item}: {weight*100}%")
        total += weight
    print(f"  合计: {total*100}%\n")
    
    # 测试初中一年级女生
    weights = get_item_weights('初一', 'female')
    print("初中一年级女生权重:")
    total = 0
    for item, weight in weights.items():
        print(f"  {item}: {weight*100}%")
        total += weight
    print(f"  合计: {total*100}%")
