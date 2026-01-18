"""检查national_standard_items表结构"""
import sqlite3

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("national_standard_items 表结构")
print("=" * 70)

cursor.execute("PRAGMA table_info(national_standard_items)")
columns = cursor.fetchall()

print("\n当前字段:")
for col in columns:
    print(f"  {col[1]:20} {col[2]:15} {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")

print("\n" + "=" * 70)
print("需要添加的字段（用于TestItemConfig组件）:")
print("=" * 70)
print("  - unit (VARCHAR(20))           # 单位，如'千克/米²'、'秒'、'厘米'等")
print("  - weight (FLOAT)               # 权重百分比，如15.0表示15%")
print("  - item_type (VARCHAR(20))      # 项目类型：required(必测)、optional(选测)")
print("  - sort_order (INTEGER)         # 排序顺序")
print("  - is_active (BOOLEAN)          # 是否启用")
print("  - scoring_criteria (JSON)      # 评分标准（优秀/良好/及格）")

conn.close()
