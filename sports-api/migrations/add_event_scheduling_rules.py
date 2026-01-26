#!/usr/bin/env python3
"""
Add scheduling_rules to events table
"""
import sys
import os

# Add backend path
backend_path = os.path.dirname(__file__).replace('migrations', '')
sys.path.insert(0, backend_path)

from sqlalchemy import text
from database import engine

def main():
    try:
        with engine.connect() as conn:
            # Check for column
            res = conn.execute(text("PRAGMA table_info(events)"))
            cols = [row[1] for row in res.fetchall()]
            
            if 'scheduling_rules' not in cols:
                print("Adding scheduling_rules column...")
                conn.execute(text("ALTER TABLE events ADD COLUMN scheduling_rules JSON"))
                print("Done.")
            else:
                print("Column already exists.")
            conn.commit()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
