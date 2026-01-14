#!/usr/bin/env python3
"""
国家标准初始化脚本
National Standards Initialization Script

初始化国家学生体质健康标准的默认版本和数据
"""

import sys
import os
from datetime import date, datetime
from sqlalchemy.orm import Session

# 添加backend路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal
from models_national_standards import (
    NationalStandardVersion, 
    NationalStandardItem, 
    StandardVersionStatus,
    StandardItemType
)
from services.national_standards_service import NationalStandardsService

def init_default_standards():
    """初始化默认的国家标准"""
    db = SessionLocal()
    
    try:
        service = NationalStandardsService(db)
        
        # 检查是否已有默认版本
        existing_version = service.get_version_by_code("2024-national-standard")
        if existing_version:
            print("默认标准版本已存在，跳过初始化")
            return
        
        print("开始初始化国家标准...")
        
        # 创建2024版国家标准
        version_data = {
            "version_name": "2024年国家学生体质健康标准",
            "version_code": "2024-national-standard",
            "description": "根据教育部最新发布的国家学生体质健康标准制定",
            "release_date": date(2024, 1, 1),
            "effective_date": date(2024, 1, 1),
            "authority": "中华人民共和国教育部",
            "document_number": "教体艺〔2024〕1号",
            "document_url": "http://www.moe.gov.cn/documents/2024/standard.pdf"
        }
        
        version = service.create_version(version_data, "system")
        print(f"创建版本成功: {version.version_name}")
        
        # 初始化标准项目数据
        standard_items = _get_default_standard_items()
        
        for item_data in standard_items:
            try:
                item = service.create_standard_item(version.id, item_data)
                print(f"创建标准项目: {item.grade} {item.gender} {item.item_name}")
            except Exception as e:
                print(f"创建标准项目失败: {item_data.get('item_name', 'Unknown')} - {str(e)}")
        
        # 激活版本
        service.activate_version(version.id, "system")
        print(f"激活版本成功: {version.version_name}")
        
        print("国家标准初始化完成！")
        
    except Exception as e:
        print(f"初始化失败: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()

def _get_default_standard_items():
    """获取默认的标准项目数据"""
    
    # 小学一年级男生标准
    primary_1_male = [
        {
            "item_code": "height_weight",
            "item_name": "身高体重",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学一年级",
            "gender": "男",
            "unit": "BMI",
            "test_method": "使用标准身高体重测量仪器",
            "scoring_criteria": {
                "excellent": {"min_bmi": 18.5, "max_bmi": 24.9, "score": 100},
                "good": {"min_bmi": 17.0, "max_bmi": 26.0, "score": 85},
                "pass": {"min_bmi": 15.0, "max_bmi": 28.0, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 1
        },
        {
            "item_code": "vital_capacity",
            "item_name": "肺活量",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学一年级",
            "gender": "男",
            "unit": "ml",
            "test_method": "使用肺活量测试仪",
            "scoring_criteria": {
                "excellent": {"min_value": 2000, "score": 100},
                "good": {"min_value": 1800, "score": 85},
                "pass": {"min_value": 1500, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 2
        },
        {
            "item_code": "run_50m",
            "item_name": "50米跑",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学一年级",
            "gender": "男",
            "unit": "秒",
            "test_method": "标准跑道，电子计时",
            "scoring_criteria": {
                "excellent": {"max_time": 8.0, "score": 100},
                "good": {"max_time": 8.5, "score": 85},
                "pass": {"max_time": 9.5, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 3
        },
        {
            "item_code": "sit_and_reach",
            "item_name": "坐位体前屈",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学一年级",
            "gender": "男",
            "unit": "cm",
            "test_method": "标准坐位体前屈测试仪",
            "scoring_criteria": {
                "excellent": {"min_distance": 15.0, "score": 100},
                "good": {"min_distance": 12.0, "score": 85},
                "pass": {"min_distance": 8.0, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 4
        },
        {
            "item_code": "skip_rope",
            "item_name": "跳绳",
            "item_type": StandardItemType.OPTIONAL.value,
            "grade": "小学一年级",
            "gender": "男",
            "unit": "个/分钟",
            "test_method": "1分钟跳绳测试",
            "scoring_criteria": {
                "excellent": {"min_count": 140, "score": 100},
                "good": {"min_count": 120, "score": 85},
                "pass": {"min_count": 100, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 5
        },
        {
            "item_code": "standing_long_jump",
            "item_name": "立定跳远",
            "item_type": StandardItemType.OPTIONAL.value,
            "grade": "小学一年级",
            "gender": "男",
            "unit": "cm",
            "test_method": "标准立定跳远测试",
            "scoring_criteria": {
                "excellent": {"min_distance": 150, "score": 100},
                "good": {"min_distance": 140, "score": 85},
                "pass": {"min_distance": 120, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 6
        }
    ]
    
    # 小学一年级女生标准
    primary_1_female = [
        {
            "item_code": "height_weight",
            "item_name": "身高体重",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学一年级",
            "gender": "女",
            "unit": "BMI",
            "test_method": "使用标准身高体重测量仪器",
            "scoring_criteria": {
                "excellent": {"min_bmi": 18.0, "max_bmi": 24.0, "score": 100},
                "good": {"min_bmi": 16.5, "max_bmi": 25.5, "score": 85},
                "pass": {"min_bmi": 15.0, "max_bmi": 27.0, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 1
        },
        {
            "item_code": "vital_capacity",
            "item_name": "肺活量",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学一年级",
            "gender": "女",
            "unit": "ml",
            "test_method": "使用肺活量测试仪",
            "scoring_criteria": {
                "excellent": {"min_value": 1800, "score": 100},
                "good": {"min_value": 1600, "score": 85},
                "pass": {"min_value": 1400, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 2
        },
        {
            "item_code": "run_50m",
            "item_name": "50米跑",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学一年级",
            "gender": "女",
            "unit": "秒",
            "test_method": "标准跑道，电子计时",
            "scoring_criteria": {
                "excellent": {"max_time": 8.5, "score": 100},
                "good": {"max_time": 9.0, "score": 85},
                "pass": {"max_time": 10.0, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 3
        },
        {
            "item_code": "sit_and_reach",
            "item_name": "坐位体前屈",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学一年级",
            "gender": "女",
            "unit": "cm",
            "test_method": "标准坐位体前屈测试仪",
            "scoring_criteria": {
                "excellent": {"min_distance": 16.0, "score": 100},
                "good": {"min_distance": 13.0, "score": 85},
                "pass": {"min_distance": 9.0, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 4
        },
        {
            "item_code": "skip_rope",
            "item_name": "跳绳",
            "item_type": StandardItemType.OPTIONAL.value,
            "grade": "小学一年级",
            "gender": "女",
            "unit": "个/分钟",
            "test_method": "1分钟跳绳测试",
            "scoring_criteria": {
                "excellent": {"min_count": 130, "score": 100},
                "good": {"min_count": 110, "score": 85},
                "pass": {"min_count": 90, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 5
        },
        {
            "item_code": "standing_long_jump",
            "item_name": "立定跳远",
            "item_type": StandardItemType.OPTIONAL.value,
            "grade": "小学一年级",
            "gender": "女",
            "unit": "cm",
            "test_method": "标准立定跳远测试",
            "scoring_criteria": {
                "excellent": {"min_distance": 140, "score": 100},
                "good": {"min_distance": 130, "score": 85},
                "pass": {"min_distance": 110, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 6
        }
    ]
    
    # 小学二年级男生标准
    primary_2_male = [
        {
            "item_code": "height_weight",
            "item_name": "身高体重",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学二年级",
            "gender": "男",
            "unit": "BMI",
            "test_method": "使用标准身高体重测量仪器",
            "scoring_criteria": {
                "excellent": {"min_bmi": 18.5, "max_bmi": 24.9, "score": 100},
                "good": {"min_bmi": 17.0, "max_bmi": 26.0, "score": 85},
                "pass": {"min_bmi": 15.0, "max_bmi": 28.0, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 1
        },
        {
            "item_code": "vital_capacity",
            "item_name": "肺活量",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学二年级",
            "gender": "男",
            "unit": "ml",
            "test_method": "使用肺活量测试仪",
            "scoring_criteria": {
                "excellent": {"min_value": 2200, "score": 100},
                "good": {"min_value": 2000, "score": 85},
                "pass": {"min_value": 1700, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 2
        },
        {
            "item_code": "run_50m",
            "item_name": "50米跑",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学二年级",
            "gender": "男",
            "unit": "秒",
            "test_method": "标准跑道，电子计时",
            "scoring_criteria": {
                "excellent": {"max_time": 7.8, "score": 100},
                "good": {"max_time": 8.3, "score": 85},
                "pass": {"max_time": 9.3, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 3
        }
    ]
    
    # 小学二年级女生标准
    primary_2_female = [
        {
            "item_code": "height_weight",
            "item_name": "身高体重",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学二年级",
            "gender": "女",
            "unit": "BMI",
            "test_method": "使用标准身高体重测量仪器",
            "scoring_criteria": {
                "excellent": {"min_bmi": 18.0, "max_bmi": 24.0, "score": 100},
                "good": {"min_bmi": 16.5, "max_bmi": 25.5, "score": 85},
                "pass": {"min_bmi": 15.0, "max_bmi": 27.0, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 1
        },
        {
            "item_code": "vital_capacity",
            "item_name": "肺活量",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学二年级",
            "gender": "女",
            "unit": "ml",
            "test_method": "使用肺活量测试仪",
            "scoring_criteria": {
                "excellent": {"min_value": 2000, "score": 100},
                "good": {"min_value": 1800, "score": 85},
                "pass": {"min_value": 1600, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 2
        },
        {
            "item_code": "run_50m",
            "item_name": "50米跑",
            "item_type": StandardItemType.REQUIRED.value,
            "grade": "小学二年级",
            "gender": "女",
            "unit": "秒",
            "test_method": "标准跑道，电子计时",
            "scoring_criteria": {
                "excellent": {"max_time": 8.3, "score": 100},
                "good": {"max_time": 8.8, "score": 85},
                "pass": {"max_time": 9.8, "score": 60},
                "fail": {"score": 0}
            },
            "weight": 1.0,
            "sort_order": 3
        }
    ]
    
    # 合并所有标准项目
    all_items = []
    all_items.extend(primary_1_male)
    all_items.extend(primary_1_female)
    all_items.extend(primary_2_male)
    all_items.extend(primary_2_female)
    
    return all_items

if __name__ == "__main__":
    init_default_standards()