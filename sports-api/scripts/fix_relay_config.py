# -*- coding: utf-8 -*-
# 测试：直接更新迎面接力的scheduling_rules

import sys
import os
import io
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import pathlib

db_path = pathlib.Path(__file__).parent.parent / "sports_teaching.db"
db_path_str = str(db_path.absolute()).replace("\\", "/")
DATABASE_URL = f"sqlite:///{db_path_str}"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

# 获取当前迎面接力配置
print("[1] 当前迎面接力的scheduling_rules:")
print("=" * 80)

result = session.execute(text("""
    SELECT id, name, scheduling_rules
    FROM events
    WHERE name = '迎面接力'
"""))
row = result.fetchone()
print(f"  ID: {row[0]}, 当前值: {row[1]}")
print(f"  scheduling_rules: {row[2]}")

# 更新为正确的配置
print("\n\n[2] 修复scheduling_rules:")
print("=" * 80)

new_rules = {
    "grouping_method": "by_class",
    "max_per_class": 10,
    "referee_count": 1,
    "venue_type": "field"
}

session.execute(text("""
    UPDATE events
    SET scheduling_rules = :rules
    WHERE name = '迎面接力'
"""), {"rules": json.dumps(new_rules)})

session.commit()

# 验证更新
result = session.execute(text("""
    SELECT scheduling_rules
    FROM events
    WHERE name = '迎面接力'
"""))
row = result.fetchone()
print(f"  更新后的值: {row[0]}")

session.close()
print("\n修复完成！请重新运行自动编排。")
