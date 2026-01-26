
import sys
import os

# Ensure current directory is in python path
sys.path.append(os.getcwd())

def test_db_connection():
    print("Testing DB Connection...")
    try:
        from database import engine
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("DB Connection OK")
    except Exception as e:
        print(f"DB Connection FAILED: {e}")
        return False
    return True

def test_model_import():
    print("Testing Model Import...")
    try:
        from models import User
        from models_sports_meet import Schedule
        print("Model Import OK")
    except Exception as e:
        print(f"Model Import FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    return True

def test_main_import():
    print("Testing Main Import...")
    try:
        import main
        print("Main Import OK")
    except Exception as e:
        print(f"Main Import FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    return True

def test_schema_integrity():
    print("Testing Schema Integrity...")
    try:
        from database import engine
        from sqlalchemy import inspect
        inspector = inspect(engine)
        columns = [c['name'] for c in inspector.get_columns('schedules')]
        if 'lane_assignments' in columns:
            print("Column 'lane_assignments' found in 'schedules'. OK")
        else:
            print("Column 'lane_assignments' NOT found in 'schedules'. FAILED")
            return False
            
    except Exception as e:
        print(f"Schema Check FAILED: {e}")
        return False
    return True

def test_user_query():
    print("Testing User Query...")
    try:
        from database import SessionLocal
        from models import User
        db = SessionLocal()
        try:
            count = db.query(User).count()
            print(f"User Query OK. Count: {count}")
        finally:
            db.close()
    except Exception as e:
        print(f"User Query FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False
    return True

if __name__ == "__main__":
    tests = [
        test_db_connection,
        test_model_import,
        test_main_import,
        test_schema_integrity,
        test_user_query
    ]
    
    all_passed = True
    for test in tests:
        print("-" * 20)
        if not test():
            all_passed = False
            print("Stopping diagnostics due to failure.")
            break
            
    if all_passed:
        print("-" * 20)
        print("All diagnostics PASSED.")
    else:
        print("-" * 20)
        print("Diagnostics FAILED.")
        sys.exit(1)
