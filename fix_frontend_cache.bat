@echo off
chcp 65001 >nul
echo ========================================
echo 清除前端缓存并重启
echo ========================================
echo.

echo [1/3] 停止前端服务...
echo 请在前端终端按 Ctrl+C 停止服务
echo 然后按任意键继续...
pause >nul

echo.
echo [2/3] 清除缓存...
cd sports-web
if exist node_modules\.cache (
    echo 删除 node_modules\.cache...
    rmdir /s /q node_modules\.cache
    echo ✓ 缓存已清除
) else (
    echo ✓ 没有缓存需要清除
)

if exist build (
    echo 删除 build 目录...
    rmdir /s /q build
    echo ✓ build 目录已清除
)

echo.
echo [3/3] 重新启动前端...
echo 前端将在新窗口中启动
start "前端服务 - http://localhost:3000" cmd /k "npm start"

echo.
echo ========================================
echo 修复完成！
echo ========================================
echo.
echo 接下来：
echo 1. 等待前端编译完成
echo 2. 在浏览器中按 Ctrl+Shift+R 强制刷新
echo 3. 或使用无痕模式打开 http://localhost:3000
echo ========================================
echo.
pause
