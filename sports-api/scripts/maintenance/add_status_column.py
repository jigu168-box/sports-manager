import sqlite3
import os

# Database file path
DB_FILE = 'sports_teaching.db'

def add_status_column():
    if not os.path.exists(DB_FILE):
        print(f"Database file {DB_FILE} not found.")
        return

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    try:
        # Check if column exists
        cursor.execute("PRAGMA table_info(results)")
        columns = [info[1] for info in cursor.fetchall()]
        
        if 'status' in columns:
            print("Column 'status' already exists in 'results' table.")
        else:
            print("Adding 'status' column to 'results' table...")
            # Add column with default value 'provisional'
            cursor.execute("ALTER TABLE results ADD COLUMN status VARCHAR(20) DEFAULT 'provisional'")
            print("Column added successfully.")
            
            # Update existing records to have 'provisional' status if null (though DEFAULT handles new inserts)
            cursor.execute("UPDATE results SET status = 'provisional' WHERE status IS NULL")
            print("Updated existing records.")
            
            conn.commit()
            
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    add_status_column()
