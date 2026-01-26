import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from sqlalchemy import text
from database import SessionLocal

db = SessionLocal()

# 检查系统学年设置
r1 = db.execute(text("SELECT setting_value FROM system_settings WHERE setting_key='current_academic_year'")).scalar()
print(f"系统学年: {r1}")

# 检查班级学年
r2 = db.execute(text("SELECT DISTINCT academic_year FROM classes")).fetchall()
print(f"班级学年: {[x[0] for x in r2]}")

# 检查班级数量
r3 = db.execute(text("SELECT academic_year, COUNT(*) FROM classes GROUP BY academic_year")).fetchall()
print(f"各学年班级数: {[(x[0], x[1]) for x in r3]}")

db.close()
