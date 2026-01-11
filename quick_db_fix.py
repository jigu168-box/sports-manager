import sqlite3
import os

print("Fixing database...")
db_path = "sports_teaching.db"

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check current structure
    cursor.execute("PRAGMA table_info(classes)")
    columns = [col[1] for col in cursor.fetchall()]
    print(f"Current columns: {columns}")
    
    if 'class_code' not in columns:
        print("Adding class_code column...")
        cursor.execute("ALTER TABLE classes ADD COLUMN class_code VARCHAR(5)")
        conn.commit()
        print("Added class_code column")
    else:
        print("class_code column already exists")
    
    conn.close()
    print("Database fix completed")
else:
    print(f"Database file not found: {db_path}")