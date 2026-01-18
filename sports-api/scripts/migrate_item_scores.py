# -*- coding: utf-8 -*-
"""
数据库迁移：添加 item_scores 字段
"""
import sqlite3
import json
import sys
sys.path.insert(0, '.')

def migrate():
    conn = sqlite3.connect('sports_teaching.db')
    cur = conn.cursor()
    
    # 检查字段是否已存在
    cur.execute("PRAGMA table_info(physical_tests)")
    columns = [col[1] for col in cur.fetchall()]
    
    if 'item_scores' in columns:
        print("item_scores 字段已存在，跳过迁移")
        conn.close()
        return
    
    # 添加 item_scores 字段
    print("添加 item_scores 字段...")
    cur.execute("ALTER TABLE physical_tests ADD COLUMN item_scores TEXT")
    conn.commit()
    print("字段添加成功！")
    
    # 重新计算并填充所有记录的 item_scores
    print("\n开始计算并填充各项得分...")
    
    from database import SessionLocal
    from models import PhysicalTest
    from services.score_calculation_service import ScoreCalculationService
    
    db = SessionLocal()
    service = ScoreCalculationService(db)
    
    tests = db.query(PhysicalTest).all()
    total = len(tests)
    updated = 0
    
    for i, test in enumerate(tests):
        try:
            result = service.calculate_all_scores(test)
            
            # 将 item_scores 转换为可序列化的格式
            item_scores_json = {}
            for item_code, score_data in result.item_scores.items():
                if score_data and score_data.get('score') is not None:
                    item_scores_json[item_code] = {
                        'score': score_data['score'],
                        'grade': score_data.get('grade')
                    }
            
            # 更新记录
            test.item_scores = item_scores_json
            test.total_score = result.standard_score
            test.bonus_score = result.bonus_score
            test.composite_score = result.total_score
            test.grade = result.grade
            
            updated += 1
            
            if (i + 1) % 100 == 0:
                print(f"  进度: {i + 1}/{total}")
                db.commit()
                
        except Exception as e:
            print(f"  错误 (test_id={test.id}): {e}")
    
    db.commit()
    db.close()
    conn.close()
    
    print(f"\n迁移完成！更新了 {updated}/{total} 条记录")

if __name__ == '__main__':
    migrate()
