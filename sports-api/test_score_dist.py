"""临时测试脚本"""
import sys
sys.path.insert(0, '.')
from database import SessionLocal
from models import PhysicalTest
from services.score_calculation_service import ScoreCalculationService

db = SessionLocal()
service = ScoreCalculationService(db)

tests = db.query(PhysicalTest).all()
total = len(tests)

grade_dist = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
changes = 0

for test in tests:
    result = service.calculate_all_scores(test)
    grade_dist[result.grade] = grade_dist.get(result.grade, 0) + 1
    if abs((test.composite_score or 0) - result.total_score) > 0.1:
        changes += 1

print(f"Total: {total}")
print(f"A: {grade_dist['A']} ({grade_dist['A']/total*100:.1f}%)")
print(f"B: {grade_dist['B']} ({grade_dist['B']/total*100:.1f}%)")
print(f"C: {grade_dist['C']} ({grade_dist['C']/total*100:.1f}%)")
print(f"D: {grade_dist['D']} ({grade_dist['D']/total*100:.1f}%)")
print(f"Changes: {changes}")

db.close()
