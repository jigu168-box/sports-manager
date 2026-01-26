
import os
import sys

log_file = "logs/app.log"
if os.path.exists(log_file):
    try:
        with open(log_file, 'r', encoding='gbk', errors='ignore') as f:
            f.seek(0, 2)
            f_size = f.tell()
            f.seek(max(f_size - 10000, 0))
            lines = f.readlines()
            # print last 50 lines
            for line in lines[-50:]:
                print(line, end='')
    except Exception as e:
        print(f"Error reading log: {e}")
else:
    print("Log file not found")
