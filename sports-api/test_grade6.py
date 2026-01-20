#!/usr/bin/env python3
"""简单测试六年级评分"""
from database import SessionLocal
from sqlalchemy import text
from services.score_calculation_service import ScoreCalculationService
from models import PhysicalTest

db = SessionLocal()

# 获取六年级测试记录
test_id = db.execute(text("SELECT pt.id FROM physical_tests pt JOIN classes c ON pt.class_id = c.id WHERE c.grade_code = '16' LIMIT 1")).scalar()

if test_id:
    test = db.query(PhysicalTest).filter(PhysicalTest.id == test_id).first()
    service = ScoreCalculationService(db)
    result = service.calculate_all_scores(test)
    
    print(f"等级: {result.grade}")
    print(f"综合分: {result.total_score}")
    print(f"各项得分数量: {len(result.item_scores)}")
    print(f"各项得分: {result.item_scores}")
else:
    print("未找到六年级测试记录")

db.close()
