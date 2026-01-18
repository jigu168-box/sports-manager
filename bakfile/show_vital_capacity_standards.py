import sqlite3
import json

conn = sqlite3.connect('sports-api/sports_teaching.db')
cursor = conn.cursor()

# 获取所有年级的肺活量评分标准
cursor.execute("""
    SELECT grade, gender, scoring_criteria 
    FROM national_standard_items 
    WHERE item_code = 'vital_capacity'
    ORDER BY 
        CASE 
            WHEN grade LIKE '小学%' THEN 1
            WHEN grade LIKE '初中%' THEN 2
            WHEN grade LIKE '高中%' THEN 3
            ELSE 4
        END,
        grade
""")

print("=" * 80)
print("肺活量评分标准表（国家学生体质健康标准2014年修订版）")
print("=" * 80)

for row in cursor.fetchall():
    grade, gender, criteria_json = row
    
    if criteria_json:
        try:
            criteria = json.loads(criteria_json)
            
            print(f"\n【{grade} - {gender}】")
            print("-" * 60)
            
            # 提取各等级标准
            excellent = criteria.get('excellent', {})
            good = criteria.get('good', {})
            pass_grade = criteria.get('pass', {})
            
            # 显示原始数据
            print(f"优秀: {excellent}")
            print(f"良好: {good}")
            print(f"及格: {pass_grade}")
            
            # 尝试提取数值
            def extract_value(obj):
                if isinstance(obj, dict):
                    return obj.get('value') or obj.get('min_count') or obj.get('min_value')
                return obj
            
            exc_val = extract_value(excellent)
            good_val = extract_value(good)
            pass_val = extract_value(pass_grade)
            
            print(f"\n数值: 优秀≥{exc_val}ml, 良好≥{good_val}ml, 及格≥{pass_val}ml")
            
        except Exception as e:
            print(f"\n【{grade} - {gender}】解析失败: {e}")

print("\n" + "=" * 80)

conn.close()
