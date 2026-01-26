
from database import engine
from sqlalchemy import inspect
import sys

def check_structure():
    inspector = inspect(engine)
    columns = [c['name'] for c in inspector.get_columns('schedules')]
    if 'lane_assignments' in columns:
        print("COLUMN_EXISTS")
    else:
        print("COLUMN_MISSING")

if __name__ == "__main__":
    check_structure()
