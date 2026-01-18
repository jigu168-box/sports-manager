#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加所有年级完整的国家体质健康标准测试项目
根据《国家学生体质健康标准（2014年修订）》
"""
import sqlite3
import json
from datetime import datetime

# 所有年级的测试项目配置
ALL_GRADES_CONFIG = {
    # 小学1-2年级（相同标准）
    "小学一年级": {"grades": ["小学一年级", "小学二年级"], "items": "primary_12"},
    # 小学3-4年级（相同标准）
    "小学三年级": {"grades": ["小学三年级", "小学四年级"], "items": "primary_34"},
    # 小学5-6年级（相同标准）
    "小学五年级": {"grades": ["小学五年级", "小学六年级"], "items": "primary_56"},
    # 初中（7-9年级，相同标准）
    "初中一年级": {"grades": ["初中一年级", "初中二年级", "初中三年级"], "items": "junior"},
    # 高中（10-12年级，相同标准）
    "高中一年级": {"grades": ["高中一年级", "高中二年级", "高中三年级"], "items": "senior"},
}

# 基础测试项目模板
BASE_ITEMS = {
    "height_weight": {
        "item_name": "身高体重", "item_type": "required", "unit": "BMI",
        "test_method": "使用标准身高体重测量仪器，身高精确到0.1cm，体重精确到0.1kg",
        "equipment_requirements": "身高体重测量仪", "weight": 15.0, "sort_order": 1
    },
    "vital_capacity": {
        "item_name": "肺活量", "item_type": "required", "unit": "ml",
        "test_method": "使用肺活量测试仪，深吸气后尽力呼出",
        "equipment_requirements": "肺活量测试仪", "weight": 15.0, "sort_order": 2
    },
    "run_50m": {
        "item_name": "50米跑", "item_type": "required", "unit": "秒",
        "test_method": "标准跑道，站立式起跑，电子计时或秒表计时",
        "equipment_requirements": "标准跑道、电子计时器", "weight": 20.0, "sort_order": 3
    },
    "sit_and_reach": {
        "item_name": "坐位体前屈", "item_type": "required", "unit": "cm",
        "test_method": "坐姿，双腿伸直，脚跟并拢，双手向前推动游标",
        "equipment_requirements": "坐位体前屈测试仪", "weight": 30.0, "sort_order": 4
    },
    "skip_rope": {
        "item_name": "1分钟跳绳", "item_type": "required", "unit": "次",
        "test_method": "双脚跳，1分钟内完成次数",
        "equipment_requirements": "跳绳、秒表", "weight": 20.0, "sort_order": 5
    },
    "standing_long_jump": {
        "item_name": "立定跳远", "item_type": "required", "unit": "cm",
        "test_method": "双脚同时起跳，测量起跳线到最近着地点的距离",
        "equipment_requirements": "立定跳远测试区", "weight": 20.0, "sort_order": 6
    },
    "run_800m": {
        "item_name": "800米跑", "item_type": "required", "unit": "分秒",
        "test_method": "标准跑道，站立式起跑",
        "equipment_requirements": "标准跑道、秒表", "weight": 20.0, "sort_order": 7
    },
    "run_1000m": {
        "item_name": "1000米跑", "item_type": "required", "unit": "分秒",
        "test_method": "标准跑道，站立式起跑",
        "equipment_requirements": "标准跑道、秒表", "weight": 20.0, "sort_order": 7
    },
    "sit_up": {
        "item_name": "1分钟仰卧起坐", "item_type": "required", "unit": "次",
        "test_method": "仰卧，双手抱头，1分钟内完成次数",
        "equipment_requirements": "仰卧起坐测试垫", "weight": 20.0, "sort_order": 6
    },
    "pull_up": {
        "item_name": "引体向上", "item_type": "required", "unit": "次",
        "test_method": "正握单杠，完成引体向上次数",
        "equipment_requirements": "单杠", "weight": 20.0, "sort_order": 6
    }
}

# 各年级段的评分标准
SCORING_STANDARDS = {
    "primary_12": {  # 小学1-2年级
        "男": {
            "height_weight": {"excellent": {"min_bmi": 15.3, "max_bmi": 17.2}, "good": {"min_bmi": 14.8, "max_bmi": 18.0}, "pass": {"min_bmi": 14.0, "max_bmi": 19.0}},
            "vital_capacity": {"excellent": {"min_value": 1400}, "good": {"min_value": 1200}, "pass": {"min_value": 1000}},
            "run_50m": {"excellent": {"max_time": 10.2}, "good": {"max_time": 10.8}, "pass": {"max_time": 11.5}},
            "sit_and_reach": {"excellent": {"min_distance": 16.1}, "good": {"min_distance": 12.4}, "pass": {"min_distance": 3.7}},
            "skip_rope": {"excellent": {"min_count": 109}, "good": {"min_count": 87}, "pass": {"min_count": 17}}
        },
        "女": {
            "height_weight": {"excellent": {"min_bmi": 14.9, "max_bmi": 16.8}, "good": {"min_bmi": 14.4, "max_bmi": 17.6}, "pass": {"min_bmi": 13.6, "max_bmi": 18.6}},
            "vital_capacity": {"excellent": {"min_value": 1300}, "good": {"min_value": 1100}, "pass": {"min_value": 900}},
            "run_50m": {"excellent": {"max_time": 10.6}, "good": {"max_time": 11.3}, "pass": {"max_time": 12.0}},
            "sit_and_reach": {"excellent": {"min_distance": 17.0}, "good": {"min_distance": 13.2}, "pass": {"min_distance": 5.8}},
            "skip_rope": {"excellent": {"min_count": 117}, "good": {"min_count": 95}, "pass": {"min_count": 17}}
        },
        "items": ["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "skip_rope"]
    },
    "primary_34": {  # 小学3-4年级
        "男": {
            "height_weight": {"excellent": {"min_bmi": 15.5, "max_bmi": 18.0}, "good": {"min_bmi": 15.0, "max_bmi": 19.0}, "pass": {"min_bmi": 14.2, "max_bmi": 20.5}},
            "vital_capacity": {"excellent": {"min_value": 1600}, "good": {"min_value": 1400}, "pass": {"min_value": 1200}},
            "run_50m": {"excellent": {"max_time": 9.6}, "good": {"max_time": 10.2}, "pass": {"max_time": 11.0}},
            "sit_and_reach": {"excellent": {"min_distance": 17.0}, "good": {"min_distance": 13.5}, "pass": {"min_distance": 5.5}},
            "skip_rope": {"excellent": {"min_count": 130}, "good": {"min_count": 109}, "pass": {"min_count": 51}}
        },
        "女": {
            "height_weight": {"excellent": {"min_bmi": 15.0, "max_bmi": 17.5}, "good": {"min_bmi": 14.5, "max_bmi": 18.5}, "pass": {"min_bmi": 13.8, "max_bmi": 20.0}},
            "vital_capacity": {"excellent": {"min_value": 1500}, "good": {"min_value": 1300}, "pass": {"min_value": 1100}},
            "run_50m": {"excellent": {"max_time": 10.0}, "good": {"max_time": 10.7}, "pass": {"max_time": 11.5}},
            "sit_and_reach": {"excellent": {"min_distance": 18.0}, "good": {"min_distance": 14.5}, "pass": {"min_distance": 7.5}},
            "skip_rope": {"excellent": {"min_count": 140}, "good": {"min_count": 117}, "pass": {"min_count": 53}}
        },
        "items": ["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "skip_rope"]
    },
    "primary_56": {  # 小学5-6年级
        "男": {
            "height_weight": {"excellent": {"min_bmi": 16.0, "max_bmi": 19.0}, "good": {"min_bmi": 15.5, "max_bmi": 20.0}, "pass": {"min_bmi": 14.5, "max_bmi": 22.0}},
            "vital_capacity": {"excellent": {"min_value": 2000}, "good": {"min_value": 1800}, "pass": {"min_value": 1500}},
            "run_50m": {"excellent": {"max_time": 9.0}, "good": {"max_time": 9.5}, "pass": {"max_time": 10.2}},
            "sit_and_reach": {"excellent": {"min_distance": 18.6}, "good": {"min_distance": 15.0}, "pass": {"min_distance": 7.5}},
            "skip_rope": {"excellent": {"min_count": 150}, "good": {"min_count": 130}, "pass": {"min_count": 87}},
            "standing_long_jump": {"excellent": {"min_distance": 185}, "good": {"min_distance": 170}, "pass": {"min_distance": 140}}
        },
        "女": {
            "height_weight": {"excellent": {"min_bmi": 15.5, "max_bmi": 18.5}, "good": {"min_bmi": 15.0, "max_bmi": 19.5}, "pass": {"min_bmi": 14.0, "max_bmi": 21.5}},
            "vital_capacity": {"excellent": {"min_value": 1900}, "good": {"min_value": 1700}, "pass": {"min_value": 1400}},
            "run_50m": {"excellent": {"max_time": 9.4}, "good": {"max_time": 10.0}, "pass": {"max_time": 10.8}},
            "sit_and_reach": {"excellent": {"min_distance": 19.5}, "good": {"min_distance": 16.0}, "pass": {"min_distance": 9.5}},
            "skip_rope": {"excellent": {"min_count": 160}, "good": {"min_count": 140}, "pass": {"min_count": 93}},
            "sit_up": {"excellent": {"min_count": 45}, "good": {"min_count": 38}, "pass": {"min_count": 26}}
        },
        "items": {
            "男": ["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "skip_rope", "standing_long_jump"],
            "女": ["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "skip_rope", "sit_up"]
        }
    },
    "junior": {  # 初中（7-9年级）
        "男": {
            "height_weight": {"excellent": {"min_bmi": 17.5, "max_bmi": 21.0}, "good": {"min_bmi": 17.0, "max_bmi": 22.0}, "pass": {"min_bmi": 16.0, "max_bmi": 24.0}},
            "vital_capacity": {"excellent": {"min_value": 3100}, "good": {"min_value": 2800}, "pass": {"min_value": 2400}},
            "run_50m": {"excellent": {"max_time": 7.9}, "good": {"max_time": 8.3}, "pass": {"max_time": 9.0}},
            "sit_and_reach": {"excellent": {"min_distance": 21.6}, "good": {"min_distance": 17.6}, "pass": {"min_distance": 10.2}},
            "standing_long_jump": {"excellent": {"min_distance": 225}, "good": {"min_distance": 205}, "pass": {"min_distance": 175}},
            "pull_up": {"excellent": {"min_count": 10}, "good": {"min_count": 7}, "pass": {"min_count": 4}},
            "run_1000m": {"excellent": {"max_time": 230}, "good": {"max_time": 250}, "pass": {"max_time": 280}}
        },
        "女": {
            "height_weight": {"excellent": {"min_bmi": 17.0, "max_bmi": 20.5}, "good": {"min_bmi": 16.5, "max_bmi": 21.5}, "pass": {"min_bmi": 15.5, "max_bmi": 23.5}},
            "vital_capacity": {"excellent": {"min_value": 2400}, "good": {"min_value": 2200}, "pass": {"min_value": 1900}},
            "run_50m": {"excellent": {"max_time": 8.8}, "good": {"max_time": 9.3}, "pass": {"max_time": 10.0}},
            "sit_and_reach": {"excellent": {"min_distance": 23.5}, "good": {"min_distance": 19.2}, "pass": {"min_distance": 12.0}},
            "standing_long_jump": {"excellent": {"min_distance": 190}, "good": {"min_distance": 173}, "pass": {"min_distance": 146}},
            "sit_up": {"excellent": {"min_count": 52}, "good": {"min_count": 45}, "pass": {"min_count": 32}},
            "run_800m": {"excellent": {"max_time": 210}, "good": {"max_time": 230}, "pass": {"max_time": 260}}
        },
        "items": {
            "男": ["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "standing_long_jump", "pull_up", "run_1000m"],
            "女": ["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "standing_long_jump", "sit_up", "run_800m"]
        }
    },
    "senior": {  # 高中（10-12年级）
        "男": {
            "height_weight": {"excellent": {"min_bmi": 18.0, "max_bmi": 22.0}, "good": {"min_bmi": 17.5, "max_bmi": 23.0}, "pass": {"min_bmi": 16.5, "max_bmi": 25.0}},
            "vital_capacity": {"excellent": {"min_value": 4000}, "good": {"min_value": 3700}, "pass": {"min_value": 3200}},
            "run_50m": {"excellent": {"max_time": 7.3}, "good": {"max_time": 7.7}, "pass": {"max_time": 8.4}},
            "sit_and_reach": {"excellent": {"min_distance": 24.9}, "good": {"min_distance": 20.2}, "pass": {"min_distance": 12.0}},
            "standing_long_jump": {"excellent": {"min_distance": 250}, "good": {"min_distance": 230}, "pass": {"min_distance": 200}},
            "pull_up": {"excellent": {"min_count": 15}, "good": {"min_count": 11}, "pass": {"min_count": 6}},
            "run_1000m": {"excellent": {"max_time": 210}, "good": {"max_time": 230}, "pass": {"max_time": 260}}
        },
        "女": {
            "height_weight": {"excellent": {"min_bmi": 17.5, "max_bmi": 21.0}, "good": {"min_bmi": 17.0, "max_bmi": 22.0}, "pass": {"min_bmi": 16.0, "max_bmi": 24.0}},
            "vital_capacity": {"excellent": {"min_value": 2800}, "good": {"min_value": 2600}, "pass": {"min_value": 2200}},
            "run_50m": {"excellent": {"max_time": 8.3}, "good": {"max_time": 8.8}, "pass": {"max_time": 9.5}},
            "sit_and_reach": {"excellent": {"min_distance": 25.8}, "good": {"min_distance": 21.0}, "pass": {"min_distance": 13.0}},
            "standing_long_jump": {"excellent": {"min_distance": 202}, "good": {"min_distance": 185}, "pass": {"min_distance": 158}},
            "sit_up": {"excellent": {"min_count": 56}, "good": {"min_count": 49}, "pass": {"min_count": 36}},
            "run_800m": {"excellent": {"max_time": 200}, "good": {"max_time": 220}, "pass": {"max_time": 250}}
        },
        "items": {
            "男": ["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "standing_long_jump", "pull_up", "run_1000m"],
            "女": ["height_weight", "vital_capacity", "run_50m", "sit_and_reach", "standing_long_jump", "sit_up", "run_800m"]
        }
    }
}

def add_all_grades():
    """添加所有年级的测试项目"""
    conn = sqlite3.connect('sports-api/sports_teaching.db')
    cursor = conn.cursor()
    
    # 获取版本ID
    cursor.execute("SELECT id FROM national_standard_versions WHERE version_name = '2014年修订版'")
    result = cursor.fetchone()
    if result:
        version_id = result[0]
    else:
        cursor.execute("""
            INSERT INTO national_standard_versions (
                version_name, version_code, description, release_date, effective_date, 
                status, is_default, created_at, updated_at
            )
            VALUES ('2014年修订版', 'V2014', '国家学生体质健康标准2014年修订版', '2014-07-01', '2014-09-01', 
                    'active', 1, ?, ?)
        """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        version_id = cursor.lastrowid
        conn.commit()
    
    print(f"使用版本ID: {version_id}")
    print("=" * 80)
    
    # 清空现有数据
    print("清理现有测试项目数据...")
    cursor.execute("DELETE FROM national_standard_items WHERE version_id = ?", (version_id,))
    conn.commit()
    print(f"已删除 {cursor.rowcount} 条旧数据\n")
    
    # 添加所有年级的测试项目
    added_count = 0
    grade_list = [
        ("小学一年级", "primary_12"), ("小学二年级", "primary_12"),
        ("小学三年级", "primary_34"), ("小学四年级", "primary_34"),
        ("小学五年级", "primary_56"), ("小学六年级", "primary_56"),
        ("初中一年级", "junior"), ("初中二年级", "junior"), ("初中三年级", "junior"),
        ("高中一年级", "senior"), ("高中二年级", "senior"), ("高中三年级", "senior")
    ]
    
    for grade_name, standard_key in grade_list:
        print(f"\n添加 {grade_name} 测试项目:")
        print("-" * 60)
        standard = SCORING_STANDARDS[standard_key]
        
        for gender in ["男", "女"]:
            # 获取该性别的测试项目列表
            if isinstance(standard.get("items"), dict):
                item_codes = standard["items"][gender]
            else:
                item_codes = standard["items"]
            
            for item_code in item_codes:
                base_item = BASE_ITEMS[item_code]
                scoring = standard[gender][item_code]
                
                cursor.execute("""
                    INSERT INTO national_standard_items (
                        version_id, item_code, item_name, item_type, grade, gender,
                        unit, test_method, equipment_requirements, scoring_criteria,
                        weight, is_active, sort_order, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    version_id, item_code, base_item["item_name"], base_item["item_type"],
                    grade_name, gender, base_item["unit"], base_item["test_method"],
                    base_item["equipment_requirements"], json.dumps(scoring, ensure_ascii=False),
                    base_item["weight"], True, base_item["sort_order"],
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
                added_count += 1
                print(f"  ✓ {gender} - {base_item['item_name']}")
    
    conn.commit()
    print("\n" + "=" * 80)
    print(f"成功添加 {added_count} 个测试项目")
    
    # 统计验证
    print("\n各年级测试项目统计:")
    print("=" * 80)
    cursor.execute("""
        SELECT grade, gender, COUNT(*) as cnt
        FROM national_standard_items
        WHERE version_id = ?
        GROUP BY grade, gender
        ORDER BY grade, gender
    """, (version_id,))
    
    results = cursor.fetchall()
    print(f"{'年级':<15} | {'性别':<5} | 项目数")
    print("-" * 40)
    for row in results:
        print(f"{row[0]:<15} | {row[1]:<5} | {row[2]}")
    
    conn.close()
    print("\n数据添加完成！")

if __name__ == "__main__":
    add_all_grades()
