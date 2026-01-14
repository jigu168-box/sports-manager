#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加完整的国家体质健康标准测试项目信息
根据《国家学生体质健康标准（2014年修订）》
"""
import sqlite3
import json
from datetime import datetime

# 国家体质健康标准测试项目完整数据
# 按照年级、性别分类的测试项目
TEST_ITEMS_DATA = {
    # 小学一、二年级
    "小学一年级": {
        "男": [
            {
                "item_code": "height_weight",
                "item_name": "身高体重",
                "item_type": "required",
                "unit": "BMI",
                "test_method": "使用标准身高体重测量仪器，身高精确到0.1cm，体重精确到0.1kg",
                "equipment_requirements": "身高体重测量仪",
                "scoring_criteria": {
                    "excellent": {"min_bmi": 15.3, "max_bmi": 17.2, "score": 100},
                    "good": {"min_bmi": 14.8, "max_bmi": 18.0, "score": 85},
                    "pass": {"min_bmi": 14.0, "max_bmi": 19.0, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 15.0,
                "sort_order": 1
            },
            {
                "item_code": "vital_capacity",
                "item_name": "肺活量",
                "item_type": "required",
                "unit": "ml",
                "test_method": "使用肺活量测试仪，深吸气后尽力呼出",
                "equipment_requirements": "肺活量测试仪",
                "scoring_criteria": {
                    "excellent": {"min_value": 1400, "score": 100},
                    "good": {"min_value": 1200, "score": 85},
                    "pass": {"min_value": 1000, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 15.0,
                "sort_order": 2
            },
            {
                "item_code": "run_50m",
                "item_name": "50米跑",
                "item_type": "required",
                "unit": "秒",
                "test_method": "标准跑道，站立式起跑，电子计时或秒表计时",
                "equipment_requirements": "标准跑道、电子计时器或秒表",
                "scoring_criteria": {
                    "excellent": {"max_time": 10.2, "score": 100},
                    "good": {"max_time": 10.8, "score": 85},
                    "pass": {"max_time": 11.5, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 20.0,
                "sort_order": 3
            },
            {
                "item_code": "sit_and_reach",
                "item_name": "坐位体前屈",
                "item_type": "required",
                "unit": "cm",
                "test_method": "坐姿，双腿伸直，脚跟并拢，双手向前推动游标",
                "equipment_requirements": "坐位体前屈测试仪",
                "scoring_criteria": {
                    "excellent": {"min_distance": 16.1, "score": 100},
                    "good": {"min_distance": 12.4, "score": 85},
                    "pass": {"min_distance": 3.7, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 30.0,
                "sort_order": 4
            },
            {
                "item_code": "skip_rope",
                "item_name": "1分钟跳绳",
                "item_type": "required",
                "unit": "次",
                "test_method": "双脚跳，1分钟内完成次数",
                "equipment_requirements": "跳绳、秒表",
                "scoring_criteria": {
                    "excellent": {"min_count": 109, "score": 100},
                    "good": {"min_count": 87, "score": 85},
                    "pass": {"min_count": 17, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 20.0,
                "sort_order": 5
            }
        ],
        "女": [
            {
                "item_code": "height_weight",
                "item_name": "身高体重",
                "item_type": "required",
                "unit": "BMI",
                "test_method": "使用标准身高体重测量仪器，身高精确到0.1cm，体重精确到0.1kg",
                "equipment_requirements": "身高体重测量仪",
                "scoring_criteria": {
                    "excellent": {"min_bmi": 14.9, "max_bmi": 16.8, "score": 100},
                    "good": {"min_bmi": 14.4, "max_bmi": 17.6, "score": 85},
                    "pass": {"min_bmi": 13.6, "max_bmi": 18.6, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 15.0,
                "sort_order": 1
            },
            {
                "item_code": "vital_capacity",
                "item_name": "肺活量",
                "item_type": "required",
                "unit": "ml",
                "test_method": "使用肺活量测试仪，深吸气后尽力呼出",
                "equipment_requirements": "肺活量测试仪",
                "scoring_criteria": {
                    "excellent": {"min_value": 1300, "score": 100},
                    "good": {"min_value": 1100, "score": 85},
                    "pass": {"min_value": 900, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 15.0,
                "sort_order": 2
            },
            {
                "item_code": "run_50m",
                "item_name": "50米跑",
                "item_type": "required",
                "unit": "秒",
                "test_method": "标准跑道，站立式起跑，电子计时或秒表计时",
                "equipment_requirements": "标准跑道、电子计时器或秒表",
                "scoring_criteria": {
                    "excellent": {"max_time": 10.6, "score": 100},
                    "good": {"max_time": 11.3, "score": 85},
                    "pass": {"max_time": 12.0, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 20.0,
                "sort_order": 3
            },
            {
                "item_code": "sit_and_reach",
                "item_name": "坐位体前屈",
                "item_type": "required",
                "unit": "cm",
                "test_method": "坐姿，双腿伸直，脚跟并拢，双手向前推动游标",
                "equipment_requirements": "坐位体前屈测试仪",
                "scoring_criteria": {
                    "excellent": {"min_distance": 17.0, "score": 100},
                    "good": {"min_distance": 13.2, "score": 85},
                    "pass": {"min_distance": 5.8, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 30.0,
                "sort_order": 4
            },
            {
                "item_code": "skip_rope",
                "item_name": "1分钟跳绳",
                "item_type": "required",
                "unit": "次",
                "test_method": "双脚跳，1分钟内完成次数",
                "equipment_requirements": "跳绳、秒表",
                "scoring_criteria": {
                    "excellent": {"min_count": 117, "score": 100},
                    "good": {"min_count": 95, "score": 85},
                    "pass": {"min_count": 17, "score": 60},
                    "fail": {"score": 0}
                },
                "weight": 20.0,
                "sort_order": 5
            }
        ]
    }
}

def add_test_items():
    """添加测试项目到数据库"""
    conn = sqlite3.connect('sports_teaching.db')
    cursor = conn.cursor()
    
    # 获取版本ID（假设使用版本1）
    cursor.execute("SELECT id FROM national_standard_versions WHERE version_name = '2014年修订版'")
    result = cursor.fetchone()
    if result:
        version_id = result[0]
    else:
        # 如果没有版本记录，创建一个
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
    
    # 清空现有的小学一年级数据（可选）
    print("清理现有的小学一年级测试项目数据...")
    cursor.execute("""
        DELETE FROM national_standard_items 
        WHERE version_id = ? AND grade = '小学一年级'
    """, (version_id,))
    conn.commit()
    print(f"已删除 {cursor.rowcount} 条旧数据")
    
    # 添加新的测试项目
    added_count = 0
    for grade, genders in TEST_ITEMS_DATA.items():
        for gender, items in genders.items():
            for item in items:
                cursor.execute("""
                    INSERT INTO national_standard_items (
                        version_id, item_code, item_name, item_type, grade, gender,
                        unit, test_method, equipment_requirements, scoring_criteria,
                        weight, is_active, sort_order, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    version_id,
                    item["item_code"],
                    item["item_name"],
                    item["item_type"],
                    grade,
                    gender,
                    item["unit"],
                    item["test_method"],
                    item["equipment_requirements"],
                    json.dumps(item["scoring_criteria"], ensure_ascii=False),
                    item["weight"],
                    True,
                    item["sort_order"],
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
                added_count += 1
                print(f"✓ 添加: {grade} - {gender} - {item['item_name']}")
    
    conn.commit()
    print("=" * 80)
    print(f"成功添加 {added_count} 个测试项目")
    
    # 验证添加的数据
    print("\n验证添加的数据:")
    print("=" * 80)
    cursor.execute("""
        SELECT grade, gender, item_name, item_type, unit, weight
        FROM national_standard_items
        WHERE version_id = ? AND grade = '小学一年级'
        ORDER BY gender, sort_order
    """, (version_id,))
    
    results = cursor.fetchall()
    for row in results:
        print(f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | 权重:{row[5]}%")
    
    conn.close()
    print("\n数据添加完成！")

if __name__ == "__main__":
    add_test_items()
