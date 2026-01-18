#!/usr/bin/env python3
"""完整的数据库初始化脚本"""

import sys
sys.path.insert(0, 'sports-api')

# 先导入所有模型（这样 Base.metadata 才能知道所有表）
import models  # 导入所有基础模型
import models_national_standards  # 导入国家标准模型

from database import engine
from base import Base
from datetime import date
import json

print("=== 开始初始化数据库 ===")

# 创建所有表
print("\n1. 创建数据库表...")
Base.metadata.create_all(bind=engine)
print("✓ 表创建完成")

# 检查创建的表
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"\n2. 已创建 {len(tables)} 个表:")
for table in tables:
    print(f"   - {table}")

# 初始化国家标准数据
print("\n3. 初始化国家标准数据...")
from database import SessionLocal
from models_national_standards import NationalStandardVersion, NationalStandardItem

db = SessionLocal()

try:
    # 创建默认版本
    version = NationalStandardVersion(
        version_name="2014年修订版",
        version_code="2014",
        release_date=date(2014, 7, 18),  # 添加发布日期
        effective_date=date(2014, 7, 18),
        is_default=True,
        status="active",
        description="《国家学生体质健康标准》2014年修订版",
        authority="教育部"
    )
    db.add(version)
    db.commit()
    db.refresh(version)
    print(f"✓ 创建版本: {version.version_name} (ID: {version.id})")
    
    # 添加三年级女生跳绳标准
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
    print(f"✓ 添加三年级女生跳绳标准")
    
    print("\n=== 初始化完成！ ===")
    print(f"版本ID: {version.id}")
    print(f"标准数: 1")
    
except Exception as e:
    print(f"\n✗ 错误: {e}")
    import traceback
    traceback.print_exc()
    db.rollback()
finally:
    db.close()
