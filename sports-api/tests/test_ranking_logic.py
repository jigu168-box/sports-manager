import sys
import os
from datetime import datetime, date

# Add parent dir to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from base import Base
import models
import models_sports_meet
from models_sports_meet import Result, Event, EventTypeEnum
from crud_sports_meet import result_crud, sports_meet_crud, event_crud

# Setup test DB (Memory SQLite)
engine = create_engine('sqlite:///:memory:', echo=False)
SessionLocal = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)

def test_ranking_logic():
    db = SessionLocal()
    try:
        # Setup Data
        meet = models_sports_meet.SportsMeet(
            name="Test Meet", start_date=date.today(), end_date=date.today(),
            registration_start=datetime.now(), registration_end=datetime.now()
        )
        db.add(meet)
        db.commit()

        # Case 1: Time Event (Ascending, Smaller is better)
        print("\n--- Testing Time Event (100m Dash) ---")
        event_time = models_sports_meet.Event(
            sports_meet_id=meet.id, name="100m Dash",
            scoring_rules={"unit": "s"} # Test scoring_rules path
        )
        # Using heuristic: '跑' in name or unit in ['秒', 's']
        event_time.name = "100米跑" 
        db.add(event_time)
        db.commit()

        # Add Results (Mixed order, including tie)
        # Students: A(10.5), B(10.2), C(10.5), D(10.8)
        # Expected Rank: B(1), A(2), C(2), D(4)
        
        results_data = [
            (1, 10.5), (2, 10.2), (3, 10.5), (4, 10.8)
        ]
        
        ids = []
        for student_id, val in results_data:
             res = Result(
                 sports_meet_id=meet.id, event_id=event_time.id,
                 registration_id=student_id, student_id=student_id, 
                 student_name=f"S{student_id}",
                 performance_value=val, is_final=True,
                 performance_unit="s" # Result has the unit
             )
             db.add(res)
             db.commit()
             ids.append(res.id)
             
        # Calculate
        result_crud.calculate_rankings(db, event_time.id)
        
        # Verify
        results = db.query(Result).filter(Result.event_id == event_time.id).order_by(Result.rank).all()
        for r in results:
            print(f"Student S{r.student_id}: Val={r.performance_value}, Rank={r.rank}")
            
        # Assertions
        rank_map = {r.student_id: r.rank for r in results}
        assert rank_map[2] == 1, "10.2 should be rank 1"
        assert rank_map[1] == 2, "10.5 should be rank 2"
        assert rank_map[3] == 2, "10.5 should be rank 2 (tie)"
        assert rank_map[4] == 4, "10.8 should be rank 4 (gap)"
        
        # Case 2: Distance Event (Descending, Larger is better)
        print("\n--- Testing Distance Event (Long Jump) ---")
        event_dist = models_sports_meet.Event(
            sports_meet_id=meet.id, name="跳远"
        )
        # No scoring_rules, rely on Result unit or heuristic (none for name '跳远' unless unit present)
        db.add(event_dist)
        db.commit()
        
        # Add Results
        # A(5.5), B(6.0), C(5.5), D(5.0)
        # Expected: B(1), A(2), C(2), D(4)
        
        results_data_dist = [
            (11, 5.5), (12, 6.0), (13, 5.5), (14, 5.0)
        ]
        
        for student_id, val in results_data_dist:
             res = Result(
                 sports_meet_id=meet.id, event_id=event_dist.id,
                 registration_id=student_id, student_id=student_id, 
                 student_name=f"S{student_id}",
                 performance_value=val, is_final=True,
                 performance_unit="m" # This should trigger DESC sort (not in time_units)
             )
             db.add(res)
        db.commit()
        
        result_crud.calculate_rankings(db, event_dist.id)
        
        results_dist = db.query(Result).filter(Result.event_id == event_dist.id).order_by(Result.rank).all()
        for r in results_dist:
            print(f"Student S{r.student_id}: Val={r.performance_value}, Rank={r.rank}")
            
        rank_map_dist = {r.student_id: r.rank for r in results_dist}
        assert rank_map_dist[12] == 1, "6.0 should be rank 1"
        assert rank_map_dist[11] == 2, "5.5 should be rank 2"
        assert rank_map_dist[13] == 2, "5.5 should be rank 2 (tie)"
        assert rank_map_dist[14] == 4, "5.0 should be rank 4"

        print("\n✅ All tests passed!")

    except Exception as e:
        print(f"❌ Test Failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_ranking_logic()
