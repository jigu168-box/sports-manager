"""为项目添加显示顺序"""
import sqlite3

db_path = "sports-api/sports_teaching.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 70)
print("为项目添加显示顺序")
print("=" * 70)

# 项目显示顺序（根据国家标准的分类）
# 1. 身体形态类：BMI
# 2. 身体机能类：肺活量
# 3. 身体素质类：50米跑、坐位体前屈、跳绳、仰卧起坐/引体向上、耐力跑、立定跳远

ITEM_ORDER = {
    'bmi': 1,                    # 身体形态
    'vital_capacity': 2,         # 身体机能
    'run_50m': 3,                # 身体素质 - 速度
    'sit_and_reach': 4,          # 身体素质 - 柔韧
    'skip_rope': 5,              # 身体素质 - 协调（小学）
    'sit_up': 6,                 # 身体素质 - 力量（女生、小学男生）
    'pull_up': 6,                # 身体素质 - 力量（初中及以上男生）
    'run_50m8x': 7,              # 身体素质 - 耐力（小学五六年级）
    'run_800m': 7,               # 身体素质 - 耐力（女生）
    'run_1000m': 7,              # 身体素质 - 耐力（男生）
    'standing_long_jump': 8,     # 身体素质 - 爆发力（大学）
}

# 步骤1：检查是否已有display_order列
print("\n步骤1：检查数据库结构")
print("-" * 70)

cursor.execute("PRAGMA table_info(national_standard_items)")
columns = cursor.fetchall()
column_names = [col[1] for col in columns]

if 'display_order' in column_names:
    print("✅ display_order列已存在")
else:
    print("添加display_order列...")
    cursor.execute("""
        ALTER TABLE national_standard_items
        ADD COLUMN display_order INTEGER DEFAULT 99
    """)
    print("✅ display_order列已添加")

# 步骤2：更新每个项目的显示顺序
print("\n步骤2：更新项目显示顺序")
print("-" * 70)

for item_code, order in ITEM_ORDER.items():
    cursor.execute("""
        UPDATE national_standard_items
        SET display_order = ?
        WHERE item_code = ?
    """, (order, item_code))
    
    count = cursor.rowcount
    if count > 0:
        print(f"  {item_code:20s} -> 顺序 {order} ({count}条记录)")

# 步骤3：验证更新结果
print("\n步骤3：验证更新结果")
print("-" * 70)

# 查看小学一年级男生的项目顺序
cursor.execute("""
    SELECT item_code, item_name, display_order
    FROM national_standard_items
    WHERE grade = '小学一年级' AND gender = '男'
    ORDER BY display_order, item_code
""")

print("\n小学一年级男生项目顺序：")
for row in cursor.fetchall():
    print(f"  {row[2]:2d}. {row[1]} ({row[0]})")

# 查看初中一年级男生的项目顺序
cursor.execute("""
    SELECT item_code, item_name, display_order
    FROM national_standard_items
    WHERE grade = '初中一年级' AND gender = '男'
    ORDER BY display_order, item_code
""")

print("\n初中一年级男生项目顺序：")
for row in cursor.fetchall():
    print(f"  {row[2]:2d}. {row[1]} ({row[0]})")

# 查看大学一二年级男生的项目顺序
cursor.execute("""
    SELECT item_code, item_name, display_order
    FROM national_standard_items
    WHERE grade = '大学一二年级' AND gender = '男'
    ORDER BY display_order, item_code
""")

print("\n大学一二年级男生项目顺序：")
for row in cursor.fetchall():
    print(f"  {row[2]:2d}. {row[1]} ({row[0]})")

# 提交更改
print("\n" + "=" * 70)
print("提交更改")
print("=" * 70)

conn.commit()
print("✅ 更改已提交")

conn.close()

print("\n" + "=" * 70)
print("完成")
print("=" * 70)

print("\n说明：")
print("  1. 身体形态类（BMI）")
print("  2. 身体机能类（肺活量）")
print("  3-8. 身体素质类（50米跑、坐位体前屈、跳绳、力量、耐力、立定跳远）")
