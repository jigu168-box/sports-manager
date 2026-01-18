print("Hello from Python!")
print("Python is working correctly.")

import sys
print(f"Python version: {sys.version}")

try:
    import fastapi
    print("FastAPI is available")
except ImportError:
    print("FastAPI is not installed")

try:
    import uvicorn
    print("Uvicorn is available")
except ImportError:
    print("Uvicorn is not installed")

print("Test completed.")