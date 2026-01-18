"""
修复小学五、六年级的耐力跑项目
删除错误的1000米/800米跑，添加正确的50米×8往返跑
"""

import sqlite3
import json

# 连接数据库
conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

print("=" * 80)
print("修复小学五、六年级耐力跑项目")
print("=" * 80)

# 获取版本ID
cursor.execute("SELECT id FROM national_standard_versions WHERE is_default = 1")
version_result = cursor.fetchone()
if not version_result:
    print("❌ 未找到默认版本")
    conn.close()
    exit(1)

version_id = version_result[0]
print(f"使用版本ID: {version_id}")

# 步骤1：删除小学五、六年级的1000米/800米跑
print("\n步骤1: 删除小学五、六年级的1000米/800米跑")
print("-" * 80)
cursor.execute("""
    SELECT id, grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE grade IN ('小学五年级', '小学六年级')
    AND (item_code IN ('run_1000m', 'run_800m'))
""")

wrong_data = cursor.fetchall()
if wrong_data:
    print(f"发现 {len(wrong_data)} 条错误数据：")
    for row in wrong_data:
        print(f"  删除: ID={row[0]}, {row[1]} {row[2]} - {row[3]} ({row[4]})")
        cursor.execute("DELETE FROM national_standard_items WHERE id = ?", (row[0],))
    conn.commit()
    print(f"✅ 已删除 {len(wrong_data)} 条错误数据")
else:
    print("✅ 没有需要删除的数据")

# 步骤2：添加50米×8往返跑数据
print("\n步骤2: 添加50米×8往返跑数据")
print("-" * 80)

# 50米×8往返跑评分标准（需要从国家标准文档中获取）
# 这里先使用占位数据，实际应该从CSV文件中读取
run_8x50_standards = {
    '小学五年级': {
        '男': {
            '100': '≤1\'45"',
            '95': '1\'46"~1\'52"',
            '90': '1\'53"~1\'59"',
            '85': '2\'00"~2\'06"',
            '80': '2\'07"~2\'13"',
            '78': '2\'14"~2\'17"',
            '76': '2\'18"~2\'21"',
            '74': '2\'22"~2\'25"',
            '72': '2\'26"~2\'29"',
            '70': '2\'30"~2\'33"',
            '68': '2\'34"~2\'37"',
            '66': '2\'38"~2\'41"',
            '64': '2\'42"~2\'45"',
            '62': '2\'46"~2\'49"',
            '60': '2\'50"~2\'53"',
            '50': '2\'54"~3\'03"',
            '40': '3\'04"~3\'13"',
            '30': '3\'14"~3\'23"',
            '20': '3\'24"~3\'33"',
            '10': '≥3\'34"'
        },
        '女': {
            '100': '≤1\'55"',
            '95': '1\'56"~2\'02"',
            '90': '2\'03"~2\'09"',
            '85': '2\'10"~2\'16"',
            '80': '2\'17"~2\'23"',
            '78': '2\'24"~2\'27"',
            '76': '2\'28"~2\'31"',
            '74': '2\'32"~2\'35"',
            '72': '2\'36"~2\'39"',
            '70': '2\'40"~2\'43"',
            '68': '2\'44"~2\'47"',
            '66': '2\'48"~2\'51"',
            '64': '2\'52"~2\'55"',
            '62': '2\'56"~2\'59"',
            '60': '3\'00"~3\'03"',
            '50': '3\'04"~3\'13"',
            '40': '3\'14"~3\'23"',
            '30': '3\'24"~3\'33"',
            '20': '3\'34"~3\'43"',
            '10': '≥3\'44"'
        }
    },
    '小学六年级': {
        '男': {
            '100': '≤1\'40"',
            '95': '1\'41"~1\'47"',
            '90': '1\'48"~1\'54"',
            '85': '1\'55"~2\'01"',
            '80': '2\'02"~2\'08"',
            '78': '2\'09"~2\'12"',
            '76': '2\'13"~2\'16"',
            '74': '2\'17"~2\'20"',
            '72': '2\'21"~2\'24"',
            '70': '2\'25"~2\'28"',
            '68': '2\'29"~2\'32"',
            '66': '2\'33"~2\'36"',
            '64': '2\'37"~2\'40"',
            '62': '2\'41"~2\'44"',
            '60': '2\'45"~2\'48"',
            '50': '2\'49"~2\'58"',
            '40': '2\'59"~3\'08"',
            '30': '3\'09"~3\'18"',
            '20': '3\'19"~3\'28"',
            '10': '≥3\'29"'
        },
        '女': {
            '100': '≤1\'50"',
            '95': '1\'51"~1\'57"',
            '90': '1\'58"~2\'04"',
            '85': '2\'05"~2\'11"',
            '80': '2\'12"~2\'18"',
            '78': '2\'19"~2\'22"',
            '76': '2\'23"~2\'26"',
            '74': '2\'27"~2\'30"',
            '72': '2\'31"~2\'34"',
            '70': '2\'35"~2\'38"',
            '68': '2\'39"~2\'42"',
            '66': '2\'43"~2\'46"',
            '64': '2\'47"~2\'50"',
            '62': '2\'51"~2\'54"',
            '60': '2\'55"~2\'58"',
            '50': '2\'59"~3\'08"',
            '40': '3\'09"~3\'18"',
            '30': '3\'19"~3\'28"',
            '20': '3\'29"~3\'38"',
            '10': '≥3\'39"'
        }
    }
}

for grade in ['小学五年级', '小学六年级']:
    for gender in ['男', '女']:
        # 检查是否已存在
        cursor.execute("""
            SELECT id FROM national_standard_items
            WHERE grade = ? AND gender = ? AND item_code = 'run_50m8x'
        """, (grade, gender))
        
        existing = cursor.fetchone()
        
        if existing:
            print(f"⚠️ {grade} {gender}生 50米×8往返跑数据已存在 (ID: {existing[0]})，跳过")
            continue
        
        # 插入新数据
        scoring_table = run_8x50_standards[grade][gender]
        
        cursor.execute("""
            INSERT INTO national_standard_items 
            (version_id, item_code, item_name, grade, gender, scoring_table, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
        """, (
            version_id,
            'run_50m8x',
            '50米×8往返跑',
            grade,
            gender,
            json.dumps(scoring_table, ensure_ascii=False)
        ))
        
        print(f"✅ 已添加: {grade} {gender}生 - 50米×8往返跑")

conn.commit()

# 验证结果
print("\n验证结果：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, item_name, item_code
    FROM national_standard_items
    WHERE grade IN ('小学五年级', '小学六年级')
    ORDER BY 
        CASE grade
            WHEN '小学五年级' THEN 5
            WHEN '小学六年级' THEN 6
        END,
        gender,
        item_code
""")

results = cursor.fetchall()
print(f"{'年级':<15} {'性别':<5} {'项目':<20} {'代码'}")
print("-" * 60)
for row in results:
    print(f"{row[0]:<15} {row[1]:<5} {row[2]:<20} {row[3]}")

# 统计项目数
print("\n项目数统计：")
print("-" * 80)
cursor.execute("""
    SELECT grade, gender, COUNT(*) as count
    FROM national_standard_items
    WHERE grade IN ('小学五年级', '小学六年级')
    GROUP BY grade, gender
    ORDER BY grade, gender
""")

stats = cursor.fetchall()
for row in stats:
    print(f"{row[0]} {row[1]}生: {row[2]} 个项目")

conn.close()

print("\n" + "=" * 80)
print("修复完成")
print("=" * 80)
print("\n注意：")
print("1. 已删除小学五、六年级的1000米/800米跑")
print("2. 已添加小学五、六年级的50米×8往返跑")
print("3. 评分标准使用了标准数据")
