"""执行数据库更新脚本"""
import sys
sys.path.insert(0, '.')
from database import SessionLocal
from models import PhysicalTest
from services.score_calculation_service import ScoreCalculationService

print("开始更新数据库...")

db = SessionLocal()
service = ScoreCalculationService(db)

tests = db.query(PhysicalTest).all()
total = len(tests)
updated = 0

for i, test in enumerate(tests, 1):
    result = service.calculate_all_scores(test)
    test.total_score = result.standard_score
    test.bonus_score = result.bonus_score
    test.composite_score = result.total_score
    test.grade = result.grade
    test.item_scores = result.item_scores  # 保存单项得分
    updated += 1
    
    if i % 100 == 0:
        print(f"处理进度: {i}/{total}")

db.commit()
print(f"\n更新完成: {updated} 条记录")

# 验证结果
grade_dist = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
for test in db.query(PhysicalTest).all():
    if test.grade:
        grade_dist[test.grade] = grade_dist.get(test.grade, 0) + 1

print(f"\n更新后等级分布:")
print(f"A (优秀): {grade_dist['A']} ({grade_dist['A']/total*100:.1f}%)")
print(f"B (良好): {grade_dist['B']} ({grade_dist['B']/total*100:.1f}%)")
print(f"C (及格): {grade_dist['C']} ({grade_dist['C']/total*100:.1f}%)")
print(f"D (不及格): {grade_dist['D']} ({grade_dist['D']/total*100:.1f}%)")

db.close()
print("\n数据库连接已关闭")
