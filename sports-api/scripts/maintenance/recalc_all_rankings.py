import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Base
from crud_sports_meet import result_crud, event_crud
from models_sports_meet import Event, Result

# Use the correct database file
DB_FILE = 'sports_teaching.db'
DATABASE_URL = f"sqlite:///{DB_FILE}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def recalc_rankings():
    db = SessionLocal()
    try:
        # Get all active events
        events = db.query(Event).filter(Event.is_active == True).all()
        print(f"Found {len(events)} events.")
        
        count = 0
        for event in events:
            # Check if there are any results for this event
            result_count = db.query(Result).filter(Result.event_id == event.id).count()
            if result_count > 0:
                print(f"Recalculating rankings for event: {event.name} (ID: {event.id})...")
                result_crud.calculate_rankings(db, event.id)
                count += 1
        
        print(f"Recalculated rankings for {count} events.")
        
        # Verify some points
        results_with_points = db.query(Result).filter(Result.points > 0).limit(5).all()
        print("\nSample results with points:")
        for r in results_with_points:
            print(f"Event: {r.event_id}, Rank: {r.rank}, Points: {r.points}, Student: {r.student_name}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    recalc_rankings()
