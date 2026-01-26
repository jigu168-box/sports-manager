# 数据迁移脚本：为现有赛程的lane_assignments添加registration_id
# 运行方式：python scripts/migrate_lane_assignments.py

import json
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# 数据库连接 - 使用正确的相对路径
script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
db_path = os.path.join(script_dir, "sports_teaching.db")
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{db_path}")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def migrate_lane_assignments():
    """为现有的lane_assignments添加registration_id字段"""
    db = SessionLocal()
    
    try:
        print("=" * 60)
        print("开始迁移 lane_assignments 数据")
        print("=" * 60)
        
        # 获取所有有lane_assignments的赛程
        result = db.execute(text("""
            SELECT s.id, s.event_id, s.sports_meet_id, s.lane_assignments
            FROM schedules s
            WHERE s.lane_assignments IS NOT NULL
        """))
        
        schedules = result.fetchall()
        print(f"找到 {len(schedules)} 个需要迁移的赛程")
        
        updated_count = 0
        skipped_count = 0
        
        for schedule in schedules:
            schedule_id = schedule[0]
            event_id = schedule[1]
            sports_meet_id = schedule[2]
            lane_assignments_raw = schedule[3]
            
            if not lane_assignments_raw:
                continue
                
            try:
                lane_assignments = json.loads(lane_assignments_raw) if isinstance(lane_assignments_raw, str) else lane_assignments_raw
            except json.JSONDecodeError:
                print(f"  [跳过] 赛程 {schedule_id}: lane_assignments JSON解析失败")
                skipped_count += 1
                continue
            
            if not lane_assignments:
                continue
                
            modified = False
            
            for assignment in lane_assignments:
                # 检查是否已有registration_id
                if 'registration_id' in assignment and assignment['registration_id']:
                    continue
                    
                student_id = assignment.get('student_id')
                if not student_id:
                    continue
                
                # 查找对应的报名记录
                reg_result = db.execute(text("""
                    SELECT id FROM registrations
                    WHERE student_id = :student_id
                      AND event_id = :event_id
                      AND sports_meet_id = :sports_meet_id
                    LIMIT 1
                """), {
                    "student_id": student_id,
                    "event_id": event_id,
                    "sports_meet_id": sports_meet_id
                })
                
                reg_row = reg_result.fetchone()
                if reg_row:
                    assignment['registration_id'] = reg_row[0]
                    modified = True
                
                # 处理团队项目中的students数组
                if 'students' in assignment:
                    for student in assignment['students']:
                        if 'registration_id' in student and student['registration_id']:
                            continue
                            
                        sid = student.get('id') or student.get('student_id')
                        if not sid:
                            continue
                            
                        s_reg_result = db.execute(text("""
                            SELECT id FROM registrations
                            WHERE student_id = :student_id
                              AND event_id = :event_id
                              AND sports_meet_id = :sports_meet_id
                            LIMIT 1
                        """), {
                            "student_id": sid,
                            "event_id": event_id,
                            "sports_meet_id": sports_meet_id
                        })
                        
                        s_reg_row = s_reg_result.fetchone()
                        if s_reg_row:
                            student['registration_id'] = s_reg_row[0]
                            student['student_id'] = sid  # 确保有student_id字段
                            modified = True
            
            if modified:
                # 更新赛程
                db.execute(text("""
                    UPDATE schedules
                    SET lane_assignments = :lane_assignments
                    WHERE id = :schedule_id
                """), {
                    "lane_assignments": json.dumps(lane_assignments, ensure_ascii=False),
                    "schedule_id": schedule_id
                })
                updated_count += 1
                print(f"  [已更新] 赛程 {schedule_id}")
        
        db.commit()
        
        print("=" * 60)
        print(f"迁移完成: 更新 {updated_count} 个赛程, 跳过 {skipped_count} 个")
        print("=" * 60)
        
    except Exception as e:
        db.rollback()
        print(f"迁移失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    migrate_lane_assignments()
