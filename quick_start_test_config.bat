@echo off
chcp 65001 >nul
echo ========================================
echo 测试项目配置页面快速启动
echo ========================================
echo.

echo [1/3] 检查数据库数据...
python check_all_grades.py
if errorlevel 1 (
    echo.
    echo 数据库中没有数据，正在初始化...
    python add_all_grades_complete.py
)

echo.
echo [2/3] 测试API接口...
echo 请确保后端服务正在运行（python sports-api/main.py）
echo 按任意键继续测试API...
pause >nul
python test_national_standards_api.py

echo.
echo [3/3] 启动说明
echo ========================================
echo 后端服务：cd sports-api && python main.py
echo 前端服务：cd sports-web && npm start
echo 访问地址：http://localhost:3000
echo 页面路径：测试项目 -> 测试项目配置
echo ========================================
echo.
echo 按任意键退出...
pause >nul
