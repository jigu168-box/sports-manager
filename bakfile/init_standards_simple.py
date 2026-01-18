#!/usr/bin/env python3
"""简单的国家标准初始化脚本"""

import sys
sys.path.insert(0, 'sports-api')

from database import SessionLocal
from models_national_standards import NationalStandardVersion, NationalStandardItem
from datetime import date
import json

def init_standards():
    db = SessionLocal()
    
    try:
        # 检查是否已有版本
        existing_version = db.query(NationalStandardVersion).first()
        if existing_version:
            print(f"已存在版本: {existing_version.version_name}")
            version = existing_version
        else:
            # 创建默认版本
            version = NationalStandardVersion(
                version_name="2014年修订版",
                version_code="2014",
                effective_date=date(2014, 7, 18),
                is_default=True,
                status="active",
                description="《国家学生体质健康标准》2014年修订版"
            )
            db.add(version)
            db.commit()
            db.refresh(version)
            print(f"创建版本: {version.version_name}")
        
        # 检查是否已有数据
        existing_items = db.query(NationalStandardItem).filter(
            NationalStandardItem.version_id == version.id
        ).count()
        
        if existing_items > 0:
            print(f"已存在 {existing_items} 条标准数据")
            return
        
        # 三年级女生跳绳标准（示例）
        skip_rope_item = NationalStandardItem(
            version_id=version.id,
            item_code="skip_rope",
            item_name="一分钟跳绳",
            item_type="skill",
            grade="三年级",
            gender="女",
            age_range="8-9",
            unit="次",
            min_value=0,
            max_value=300,
            test_method="1分钟跳绳测试",
            equipment_requirements="跳绳、计时器",
            scoring_criteria=json.dumps({
                "excellent": {"min_count": 160, "score": 100},
                "good": {"min_count": 140, "score": 85},
                "pass": {"min_count": 93, "score": 60}
            }),
            weight=0.2,
            is_active=True,
            sort_order=6
        )
        
        db.add(skip_rope_item)
        db.commit()
        
        print("初始化完成！")
        print(f"版本ID: {version.id}")
        print(f"添加了三年级女生跳绳标准")
        
    except Exception as e:
        print(f"错误: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_standards()
