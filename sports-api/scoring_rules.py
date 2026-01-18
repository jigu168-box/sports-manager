"""
国家学生体质健康标准评分规则
根据《国家学生体质健康标准（2014年修订）》
"""

# 评分规则说明
SCORING_RULES = {
    "total_score": {
        "max": 120,  # 总分满分
        "standard_score": 100,  # 标准分满分
        "bonus_score": 20  # 附加分满分
    },
    
    "grade_levels": {
        "excellent": {"min": 90.0, "label": "优秀"},
        "good": {"min": 80.0, "max": 89.9, "label": "良好"},
        "pass": {"min": 60.0, "max": 79.9, "label": "及格"},
        "fail": {"max": 59.9, "label": "不及格"}
    },
    
    # 加分指标配置
    "bonus_items": {
        "primary": {  # 小学
            "items": ["skip_rope"],  # 1分钟跳绳
            "max_bonus": 20  # 最大加分20分
        },
        "junior": {  # 初中
            "male": ["pull_up", "run_1000m"],  # 引体向上、1000米跑
            "female": ["sit_up", "run_800m"],  # 1分钟仰卧起坐、800米跑
            "max_bonus_per_item": 10  # 每项最大加分10分
        },
        "senior": {  # 高中
            "male": ["pull_up", "run_1000m"],
            "female": ["sit_up", "run_800m"],
            "max_bonus_per_item": 10
        },
        "university": {  # 大学
            "male": ["pull_up", "run_1000m"],
            "female": ["sit_up", "run_800m"],
            "max_bonus_per_item": 10
        }
    },
    
    # 共性指标（所有年级都有）
    "common_indicators": [
        "bmi",  # 体重指数（身高、体重）
        "vital_capacity",  # 肺活量
        "run_50m",  # 50米跑
        "sit_and_reach"  # 坐位体前屈
    ],
    
    # 毕业成绩计算规则
    "graduation": {
        "current_year_weight": 0.5,  # 毕业当年成绩占50%
        "other_years_weight": 0.5,  # 其他学年平均成绩占50%
        "min_pass_score": 50  # 毕业最低分数线
    },
    
    # 评优评奖规则
    "awards": {
        "min_for_awards": 80.0,  # 良好及以上才能评优评奖
        "min_for_sports_credit": 90.0  # 优秀才能获体育奖学分
    },
    
    # 补测规则
    "retest": {
        "allowed": True,  # 允许补测
        "max_times": 1  # 每学年最多补测1次
    }
}

# 测试项目权重配置（已在数据库中）
TEST_ITEM_WEIGHTS = {
    "primary_12": {  # 小学1-2年级
        "bmi": 15,
        "vital_capacity": 15,
        "run_50m": 20,
        "sit_and_reach": 30,
        "skip_rope": 20
    },
    "primary_34": {  # 小学3-4年级
        "bmi": 15,
        "vital_capacity": 15,
        "run_50m": 20,
        "sit_and_reach": 20,
        "skip_rope": 20,
        "sit_up": 10
    },
    "primary_56": {  # 小学5-6年级
        "bmi": 15,
        "vital_capacity": 15,
        "run_50m": 20,
        "sit_and_reach": 10,
        "skip_rope": 10,
        "sit_up": 20,
        "run_50m_8x": 10
    },
    "junior_senior_university": {  # 初中、高中、大学
        "bmi": 15,
        "vital_capacity": 15,
        "run_50m": 20,
        "sit_and_reach": 10,
        "standing_long_jump": 10,
        "pull_up_or_sit_up": 10,  # 男生引体向上/女生仰卧起坐
        "run_1000m_or_800m": 20  # 男生1000米/女生800米
    }
}

def calculate_standard_score(test_results, weights):
    """
    计算标准分
    标准分 = Σ(单项得分 × 权重)
    """
    total = 0
    for item, score in test_results.items():
        weight = weights.get(item, 0)
        total += score * (weight / 100)
    return min(total, 100)  # 标准分最高100分

def calculate_bonus_score(test_results, grade_level, gender):
    """
    计算附加分
    对成绩超过100分的加分指标进行加分
    """
    bonus = 0
    bonus_config = SCORING_RULES["bonus_items"].get(grade_level)
    
    if not bonus_config:
        return 0
    
    if grade_level == "primary":
        # 小学：1分钟跳绳加分
        skip_rope_score = test_results.get("skip_rope", 0)
        if skip_rope_score > 100:
            bonus = min((skip_rope_score - 100) * 0.2, 20)  # 最多加20分
    else:
        # 初中、高中、大学
        bonus_items = bonus_config.get(gender, [])
        for item in bonus_items:
            item_score = test_results.get(item, 0)
            if item_score > 100:
                bonus += min((item_score - 100) * 0.1, 10)  # 每项最多加10分
    
    return min(bonus, 20)  # 附加分最高20分

def calculate_total_score(test_results, weights, grade_level, gender):
    """
    计算学年总分
    总分 = 标准分 + 附加分（最高120分）
    """
    standard = calculate_standard_score(test_results, weights)
    bonus = calculate_bonus_score(test_results, grade_level, gender)
    return min(standard + bonus, 120)

def get_grade_level(total_score):
    """
    根据总分获取等级
    """
    if total_score >= 90.0:
        return "excellent"
    elif total_score >= 80.0:
        return "good"
    elif total_score >= 60.0:
        return "pass"
    else:
        return "fail"

def calculate_graduation_score(current_year_score, other_years_scores):
    """
    计算毕业成绩
    毕业成绩 = 毕业当年成绩×50% + 其他学年平均成绩×50%
    """
    other_years_avg = sum(other_years_scores) / len(other_years_scores) if other_years_scores else 0
    return current_year_score * 0.5 + other_years_avg * 0.5

def can_participate_in_awards(total_score):
    """
    判断是否可以参加评优评奖
    """
    return total_score >= SCORING_RULES["awards"]["min_for_awards"]

def can_get_sports_credit(total_score):
    """
    判断是否可以获得体育奖学分
    """
    return total_score >= SCORING_RULES["awards"]["min_for_sports_credit"]

def can_graduate(graduation_score):
    """
    判断是否达到毕业要求
    """
    return graduation_score >= SCORING_RULES["graduation"]["min_pass_score"]
