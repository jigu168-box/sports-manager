import sys
import os
from sqlalchemy import create_engine, func, desc, case
from sqlalchemy.orm import sessionmaker

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Base
import models # Ensure all models are loaded
from models_sports_meet import Registration, Result, ResultStatusEnum

# DB setup
DB_FILE = 'sports_teaching.db'
DATABASE_URL = f"sqlite:///{DB_FILE}"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def verify_standings():
    db = SessionLocal()
    try:
        print("Verifying Standings Data...")
        
        # Emulate get_full_standings logic
        class_stats = db.query(
            Registration.class_name,
            func.sum(Result.points).label("total_points"),
            func.count(case((Result.rank == 1, 1))).label("gold"),
            func.count(case((Result.rank == 2, 1))).label("silver"),
            func.count(case((Result.rank == 3, 1))).label("bronze")
        ).join(
            Result, Result.registration_id == Registration.id
        ).filter(
            Result.is_final == True,
            # Result.status.in_([ResultStatusEnum.verified, ResultStatusEnum.confirmed]) 
            # Note: The API requires 'verified' or 'confirmed'. 
            # I need to check if my results have these statuses.
        ).group_by(Registration.class_name).order_by(desc("total_points")).limit(10).all()

        print("\n--- Raw Standings (Check Points) ---")
        if not class_stats:
            print("No standings data found! (Check Result.status)")
        
        for row in class_stats:
            print(f"Class: {row.class_name}, Points: {row.total_points}, G/S/B: {row.gold}/{row.silver}/{row.bronze}")

        # Check Result Statuses
        print("\n--- Result Status Check ---")
        status_counts = db.query(Result.status, func.count(Result.id)).group_by(Result.status).all()
        for status, count in status_counts:
            print(f"Status '{status}': {count}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    verify_standings()
