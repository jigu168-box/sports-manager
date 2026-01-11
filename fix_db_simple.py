#!/usr/bin/env python3
import sqlite3

# Connect to database
conn = sqlite3.connect("sports_teaching.db")
cursor = conn.cursor()

try:
    # Check if class_code column exists
    cursor.execute("PRAGMA table_info(classes)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'class_code' not in columns:
        print("Adding class_code column...")
        cursor.execute("ALTER TABLE classes ADD COLUMN class_code VARCHAR(5)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_classes_class_code ON classes(class_code)")
        conn.commit()
        print("✅ Added class_code column successfully")
    else:
        print("✅ class_code column already exists")
    
    # Show current table structure
    cursor.execute("PRAGMA table_info(classes)")
    columns = cursor.fetchall()
    print("\nCurrent classes table structure:")
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
        
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()