@echo off
title Frontend Start
color 0B

echo Starting frontend...

if not exist "frontend" (
    echo ERROR: frontend directory not found
    pause
    exit /b 1
)

cd frontend

if not exist "package.json" (
    echo ERROR: package.json not found
    pause
    exit /b 1
)

if not exist "node_modules" (
    echo Installing dependencies...
    npm install
)

echo Starting Vite server...
echo Server will be available at: http://localhost:5173
echo Press Ctrl+C to stop

npm run dev

cd ..
pause