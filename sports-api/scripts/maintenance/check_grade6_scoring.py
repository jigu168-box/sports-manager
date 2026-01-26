#!/usr/bin/env python3
"""深入调试六年级评分计算问题"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from database import SessionLocal
from sqlalchemy import text
from services.score_calculation_service import ScoreCalculationService, GRADE_MAPPING
from models import PhysicalTest

db = SessionLocal()

print("=" * 60)
print("深入调试六年级评分计算")
print("=" * 60)

# 1. 获取一个六年级学生的体测记录
print("\n1. 获取六年级学生体测记录:")
test_result = db.execute(text('''
    SELECT pt.id, pt.student_id, s.real_name, pt.height, pt.weight, 
           pt.vital_capacity, pt.run_50m, pt.sit_and_reach, pt.skip_rope, pt.sit_up, pt.run_50m_8x
    FROM physical_tests pt
    JOIN students s ON pt.student_id = s.id
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade_code = '16'
    LIMIT 1
''')).fetchone()

if not test_result:
    print("❌ 未找到六年级体测记录!")
    db.close()
    exit()

test_id = test_result[0]
student_id = test_result[1]
print(f"测试ID: {test_id}, 学生ID: {student_id}, 姓名: {test_result[2]}")
print(f"身高: {test_result[3]}, 体重: {test_result[4]}, 肺活量: {test_result[5]}")
print(f"50米: {test_result[6]}, 坐位体前屈: {test_result[7]}, 跳绳: {test_result[8]}")
print(f"仰卧起坐: {test_result[9]}, 50x8: {test_result[10]}")

# 2. 测试评分计算服务
print("\n2. 测试评分计算服务:")
service = ScoreCalculationService(db)

# 获取学生信息
student_info = service._get_student_info(student_id)
print(f"学生信息: {student_info}")

if not student_info:
    print("❌ 无法获取学生信息!")
    db.close()
    exit()

grade = student_info.get('grade')
gender = student_info.get('gender')
gender_cn = '男' if gender == 'male' else '女'

print(f"年级: {grade}, 性别: {gender_cn}")

# 3. 检查年级映射
print("\n3. 检查年级映射:")
standard_grade = GRADE_MAPPING.get(grade, grade)
print(f"原始年级: '{grade}' -> 标准年级: '{standard_grade}'")

# 4. 加载评分标准
print("\n4. 加载评分标准:")
standards = service._load_scoring_standards(grade, gender_cn)
print(f"加载到 {len(standards)} 个评分标准")
if standards:
    print("标准项目列表:")
    for key, value in standards.items():
        scoring_table = value.get('scoringTable', {})
        print(f"  - {key}: {len(scoring_table)} 个分数档")
else:
    print("❌ 未加载到评分标准!")
    
    # 尝试直接查询数据库
    print("\n  尝试直接查询国家标准表...")
    result = db.execute(text('''
        SELECT item_code, item_name, grade, gender 
        FROM national_standard_items 
        WHERE grade = :grade AND gender = :gender
    '''), {'grade': standard_grade, 'gender': gender_cn}).fetchall()
    
    print(f"  查询结果 ({len(result)} 条):")
    for r in result:
        print(f"    {r}")

# 5. 获取测试记录并计算
print("\n5. 执行完整评分计算:")
test = db.query(PhysicalTest).filter(PhysicalTest.id == test_id).first()

# 提取测试项目
test_items = service._extract_test_items(test)
print(f"测试项目数据: {test_items}")

# 计算各项得分
if standards:
    print("\n6. 计算各项目得分:")
    for item_code, value in test_items.items():
        if value is not None and item_code not in ('height', 'weight'):
            result = service._calculate_item_score(item_code, value, standards, test_items)
            print(f"  {item_code}: 值={value} -> 得分={result}")

# 7. 完整计算
print("\n7. 完整计算结果:")
score_result = service.calculate_all_scores(test)
print(f"标准分: {score_result.standard_score}")
print(f"加分: {score_result.bonus_score}")
print(f"综合分: {score_result.total_score}")
print(f"等级: {score_result.grade}")
print(f"各项得分: {score_result.item_scores}")

db.close()
