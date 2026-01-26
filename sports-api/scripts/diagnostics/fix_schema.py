
from database import engine
from sqlalchemy import text

def fix_schema():
    with engine.connect() as conn:
        try:
            # Check if column exists again to be safe
            result = conn.execute(text("PRAGMA table_info(schedules)")).fetchall()
            columns = [row[1] for row in result]
            if 'lane_assignments' not in columns:
                print("Adding lane_assignments column...")
                conn.execute(text("ALTER TABLE schedules ADD COLUMN lane_assignments JSON"))
                conn.commit()
                print("Column added successfully.")
            else:
                print("Column already exists.")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    fix_schema()
