
import os
import sys

# Add parent directory to path to allow importing modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import engine
from sqlalchemy import text

def add_columns():
    with engine.connect() as conn:
        try:
            # Check existing columns
            result = conn.execute(text("PRAGMA table_info(schedules)")).fetchall()
            existing_columns = [row[1] for row in result]
            
            # Add gender column if missing
            if 'gender' not in existing_columns:
                print("Adding 'gender' column...")
                conn.execute(text("ALTER TABLE schedules ADD COLUMN gender VARCHAR(10)"))
                print("'gender' column added.")
            else:
                print("'gender' column already exists.")
                
            # Add grade column if missing
            if 'grade' not in existing_columns:
                print("Adding 'grade' column...")
                conn.execute(text("ALTER TABLE schedules ADD COLUMN grade VARCHAR(20)"))
                print("'grade' column added.")
            else:
                print("'grade' column already exists.")

            conn.commit()
            print("Migration completed successfully.")
            
        except Exception as e:
            print(f"Error during migration: {e}")
            conn.rollback()

if __name__ == "__main__":
    add_columns()
