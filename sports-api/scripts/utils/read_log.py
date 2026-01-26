
import os

log_file = "logs/app.log"
if os.path.exists(log_file):
    try:
        with open(log_file, 'rb') as f:
            f.seek(-10000, 2)  # Read last 10KB
            content = f.read().decode('utf-8', errors='ignore')
            print(content)
    except Exception as e:
        print(f"Error reading log: {e}")
else:
    print("Log file not found")
