
import sys
import os

# Add sports-api directory to sys.path
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
api_dir = os.path.join(root_dir, 'sports-api')
sys.path.append(api_dir)

from sqlalchemy import text
from database import engine

def add_columns():
    with engine.connect() as conn:
        try:
            print("Attempting to add column max_participants_per_class_male...")
            try:
                conn.execute(text("ALTER TABLE events ADD COLUMN max_participants_per_class_male INTEGER"))
                conn.commit()
                print("Successfully added max_participants_per_class_male")
            except Exception as e:
                print(f"Failed to add male column (maybe exists): {e}")

            print("Attempting to add column max_participants_per_class_female...")
            try:
                conn.execute(text("ALTER TABLE events ADD COLUMN max_participants_per_class_female INTEGER"))
                conn.commit()
                print("Successfully added max_participants_per_class_female")
            except Exception as e:
                print(f"Failed to add female column (maybe exists): {e}")

        except Exception as e:
            print(f"Connection error: {e}")

if __name__ == "__main__":
    add_columns()
