
import os
import sys

log_file = "logs/app.log"
if os.path.exists(log_file):
    try:
        with open(log_file, 'r', encoding='gbk', errors='ignore') as f:
            # Move to end
            f.seek(0, 2)
            f_size = f.tell()
            # Read last 5000 bytes
            f.seek(max(f_size - 5000, 0))
            content = f.read()
            print(content)
    except Exception as e:
        print(f"Error reading log: {e}")
else:
    print("Log file not found")
