#!/usr/bin/env python3
"""
重新计算并存储所有体测记录的分数
特别是修复六年级的分数问题
"""

from database import SessionLocal
from sqlalchemy import text
from services.score_calculation_service import ScoreCalculationService
from models import PhysicalTest
import json

db = SessionLocal()

print("=" * 60)
print("重新计算所有体测记录的分数")
print("=" * 60)

# 获取所有需要重新计算的体测记录（优先六年级）
result = db.execute(text('''
    SELECT pt.id, c.grade_code, c.grade
    FROM physical_tests pt
    JOIN classes c ON pt.class_id = c.id
    ORDER BY c.grade_code DESC
''')).fetchall()

total = len(result)
print(f"找到 {total} 条体测记录需要处理")

service = ScoreCalculationService(db)

success = 0
errors = 0
by_grade = {}

for i, (test_id, grade_code, grade) in enumerate(result):
    try:
        test = db.query(PhysicalTest).filter(PhysicalTest.id == test_id).first()
        if not test:
            continue
        
        # 计算分数
        score_result = service.calculate_all_scores(test)
        
        # 更新数据库 - 包括所有分数字段
        test.item_scores = score_result.item_scores
        test.total_score = score_result.total_score  # 综合分
        test.bonus_score = score_result.bonus_score
        test.composite_score = score_result.total_score  # 统计API使用这个字段
        test.grade = score_result.grade
        
        # 统计
        by_grade[grade_code] = by_grade.get(grade_code, 0) + 1
        success += 1
        
        # 定期提交
        if (i + 1) % 100 == 0:
            db.commit()
            print(f"  已处理 {i + 1}/{total} 条记录...")
            
    except Exception as e:
        errors += 1
        print(f"  ❌ 记录 {test_id} 处理失败: {e}")

# 最终提交
db.commit()

print(f"\n✅ 处理完成!")
print(f"  成功: {success}")
print(f"  失败: {errors}")
print(f"\n各年级处理统计:")
for grade_code in sorted(by_grade.keys()):
    print(f"  年级编码 {grade_code}: {by_grade[grade_code]} 条")

# 验证六年级结果
print("\n验证六年级结果:")
result = db.execute(text('''
    SELECT pt.id, pt.total_score, pt.grade, 
           json_extract(pt.item_scores, '$.bmi.score') as bmi_score
    FROM physical_tests pt
    JOIN classes c ON pt.class_id = c.id
    WHERE c.grade_code = '16'
    LIMIT 5
''')).fetchall()

for r in result:
    print(f"  ID: {r[0]}, 综合分: {r[1]}, 等级: {r[2]}, BMI分: {r[3]}")

db.close()
