@echo off
title Frontend Test
color 0B

echo Starting frontend test...

echo Checking Node.js...
node --version

echo Checking npm...
npm --version

echo Checking frontend directory...
if exist "frontend" (
    echo Frontend directory exists
) else (
    echo Frontend directory NOT found
    pause
    exit /b 1
)

echo Changing to frontend directory...
cd frontend

echo Current directory: %CD%

echo Checking package.json...
if exist "package.json" (
    echo package.json exists
) else (
    echo package.json NOT found
    pause
    exit /b 1
)

echo Checking node_modules...
if exist "node_modules" (
    echo node_modules exists
) else (
    echo Installing dependencies...
    npm install
)

echo Starting Vite...
npm run dev

cd ..
pause