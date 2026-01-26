"""
修复耐力跑评分表数据
直接更新已知的记录ID
"""

import sqlite3
import json

# 正确的国家标准数据（从CSV解析）
ENDURANCE_STANDARDS = {
    # ID 174: 男生 小学五年级 50米x8
    174: {
        "100": "1'36\"", "95": "1'39\"", "90": "1'42\"", "85": "1'45\"", "80": "1'48\"",
        "78": "1'51\"", "76": "1'54\"", "74": "1'57\"", "72": "2'00\"", "70": "2'03\"",
        "68": "2'06\"", "66": "2'09\"", "64": "2'12\"", "62": "2'15\"", "60": "2'18\"",
        "50": "2'22\"", "40": "2'26\"", "30": "2'30\"", "20": "2'34\"", "10": "2'38\""
    },
    # ID 175: 女生 小学五年级 50米x8
    175: {
        "100": "1'41\"", "95": "1'44\"", "90": "1'47\"", "85": "1'50\"", "80": "1'53\"",
        "78": "1'56\"", "76": "1'59\"", "74": "2'02\"", "72": "2'05\"", "70": "2'08\"",
        "68": "2'11\"", "66": "2'14\"", "64": "2'17\"", "62": "2'20\"", "60": "2'23\"",
        "50": "2'27\"", "40": "2'31\"", "30": "2'35\"", "20": "2'39\"", "10": "2'43\""
    },
    # ID 176: 男生 小学六年级 50米x8
    176: {
        "100": "1'30\"", "95": "1'33\"", "90": "1'36\"", "85": "1'39\"", "80": "1'42\"",
        "78": "1'45\"", "76": "1'48\"", "74": "1'51\"", "72": "1'54\"", "70": "1'57\"",
        "68": "2'00\"", "66": "2'03\"", "64": "2'06\"", "62": "2'09\"", "60": "2'12\"",
        "50": "2'16\"", "40": "2'20\"", "30": "2'24\"", "20": "2'28\"", "10": "2'32\""
    },
    # ID 177: 女生 小学六年级 50米x8
    177: {
        "100": "1'37\"", "95": "1'40\"", "90": "1'43\"", "85": "1'46\"", "80": "1'49\"",
        "78": "1'52\"", "76": "1'55\"", "74": "1'58\"", "72": "2'01\"", "70": "2'04\"",
        "68": "2'07\"", "66": "2'10\"", "64": "2'13\"", "62": "2'16\"", "60": "2'19\"",
        "50": "2'23\"", "40": "2'27\"", "30": "2'31\"", "20": "2'35\"", "10": "2'39\""
    },
}

def fix_scoring_tables():
    conn = sqlite3.connect('sports_teaching.db')
    cur = conn.cursor()
    
    print("=== 修复50米x8评分表 ===\n")
    
    # 先显示修复前的数据
    print("修复前:")
    for record_id in ENDURANCE_STANDARDS.keys():
        cur.execute("SELECT grade, gender, scoring_table FROM national_standard_items WHERE id = ?", (record_id,))
        result = cur.fetchone()
        if result:
            table = json.loads(result[2]) if result[2] else {}
            print(f"  ID {record_id} ({result[0]} {result[1]}): 100分={table.get('100', 'N/A')}")
    
    print("\n正在更新...")
    
    updated_count = 0
    for record_id, scoring_table in ENDURANCE_STANDARDS.items():
        scoring_json = json.dumps(scoring_table, ensure_ascii=False)
        
        cur.execute("""
            UPDATE national_standard_items 
            SET scoring_table = ?
            WHERE id = ?
        """, (scoring_json, record_id))
        
        if cur.rowcount > 0:
            updated_count += 1
    
    conn.commit()
    print(f"更新完成: {updated_count} 条记录\n")
    
    # 验证更新
    print("修复后:")
    for record_id in ENDURANCE_STANDARDS.keys():
        cur.execute("SELECT grade, gender, scoring_table FROM national_standard_items WHERE id = ?", (record_id,))
        result = cur.fetchone()
        if result:
            table = json.loads(result[2]) if result[2] else {}
            print(f"  ID {record_id} ({result[0]} {result[1]}): 100分={table.get('100', 'N/A')}")
    
    conn.close()
    print("\n✓ 50米x8评分表修复完成！")


if __name__ == '__main__':
    fix_scoring_tables()
