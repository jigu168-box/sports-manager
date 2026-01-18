#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
添加仰卧起坐评分标准到数据库
"""

import sys
sys.path.append('sports-api')

from sqlalchemy.orm import Session
from database import engine, SessionLocal
from models_national_standards import NationalStandardVersion, NationalStandardItem
import json

def add_situp_standards():
    """添加小学三、四年级仰卧起坐评分标准"""
    db = SessionLocal()
    
    try:
        # 获取2014版本
        version = db.query(NationalStandardVersion).filter_by(version_code='2014').first()
        if not version:
            print("错误：未找到2014版本")
            return
        
        print(f"使用版本: {version.version_name} (ID: {version.id})")
        
        # 小学三、四年级仰卧起坐评分标准
        situp_standards = [
            # 三年级女生
            {
                "version_id": version.id,
                "item_code": "sit_up",
                "item_name": "一分钟仰卧起坐",
                "item_type": "count",
                "grade": "小学三年级",
                "gender": "女",
                "unit": "次",
                "scoring_criteria": json.dumps({
                    "excellent": {"value": "26"},
                    "good": {"value": "22"},
                    "pass": {"value": "18"}
                }, ensure_ascii=False),
                "weight": 1.0,
                "is_active": True,
                "sort_order": 7
            },
            # 三年级男生
            {
                "version_id": version.id,
                "item_code": "sit_up",
                "item_name": "一分钟仰卧起坐",
                "item_type": "count",
                "grade": "小学三年级",
                "gender": "男",
                "unit": "次",
                "scoring_criteria": json.dumps({
                    "excellent": {"value": "28"},
                    "good": {"value": "24"},
                    "pass": {"value": "20"}
                }, ensure_ascii=False),
                "weight": 1.0,
                "is_active": True,
                "sort_order": 7
            },
            # 四年级女生
            {
                "version_id": version.id,
                "item_code": "sit_up",
                "item_name": "一分钟仰卧起坐",
                "item_type": "count",
                "grade": "小学四年级",
                "gender": "女",
                "unit": "次",
                "scoring_criteria": json.dumps({
                    "excellent": {"value": "28"},
                    "good": {"value": "24"},
                    "pass": {"value": "20"}
                }, ensure_ascii=False),
                "weight": 1.0,
                "is_active": True,
                "sort_order": 7
            },
            # 四年级男生
            {
                "version_id": version.id,
                "item_code": "sit_up",
                "item_name": "一分钟仰卧起坐",
                "item_type": "count",
                "grade": "小学四年级",
                "gender": "男",
                "unit": "次",
                "scoring_criteria": json.dumps({
                    "excellent": {"value": "30"},
                    "good": {"value": "26"},
                    "pass": {"value": "22"}
                }, ensure_ascii=False),
                "weight": 1.0,
                "is_active": True,
                "sort_order": 7
            }
        ]
        
        # 添加标准
        added_count = 0
        for std in situp_standards:
            # 检查是否已存在
            existing = db.query(NationalStandardItem).filter_by(
                version_id=std["version_id"],
                item_code=std["item_code"],
                grade=std["grade"],
                gender=std["gender"]
            ).first()
            
            if existing:
                print(f"已存在: {std['grade']} {std['gender']} {std['item_name']}")
                continue
            
            # 创建新记录
            item = NationalStandardItem(**std)
            db.add(item)
            added_count += 1
            print(f"✓ 添加: {std['grade']} {std['gender']} {std['item_name']}")
        
        db.commit()
        print(f"\n成功添加 {added_count} 条仰卧起坐评分标准")
        
    except Exception as e:
        db.rollback()
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    add_situp_standards()
