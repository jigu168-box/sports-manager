# ========================================
# 体测系统开发环境启动脚本 (PowerShell版本)
# 自动启动前端和后端服务
# ========================================

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  体测系统开发环境启动" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查Python是否安装
try {
    $pythonVersion = python --version 2>$null
    Write-Host "[✓] $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[错误] 未找到Python，请先安装Python 3.8+" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}

# 检查Node.js是否安装
try {
    $nodeVersion = node --version 2>$null
    Write-Host "[✓] Node.js $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "[错误] 未找到Node.js，请先安装Node.js 16+" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}

Write-Host ""

# 检查项目目录
if (-not (Test-Path "sports-api")) {
    Write-Host "[错误] 未找到 sports-api 目录" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}

if (-not (Test-Path "sports-web")) {
    Write-Host "[错误] 未找到 sports-web 目录" -ForegroundColor Red
    Read-Host "按回车键退出"
    exit 1
}

Write-Host "[✓] 项目目录检查通过" -ForegroundColor Green
Write-Host ""

# 检查前端依赖
if (-not (Test-Path "sports-web\node_modules")) {
    Write-Host "[提示] 前端依赖未安装，正在安装..." -ForegroundColor Yellow
    Set-Location sports-web
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[错误] 前端依赖安装失败" -ForegroundColor Red
        Set-Location ..
        Read-Host "按回车键退出"
        exit 1
    }
    Set-Location ..
    Write-Host "[✓] 前端依赖安装完成" -ForegroundColor Green
    Write-Host ""
}

# 提示后端依赖
Write-Host "[提示] 确保后端Python依赖已安装" -ForegroundColor Yellow
Write-Host "       如需安装: cd sports-api && pip install -r requirements.txt" -ForegroundColor Gray
Write-Host ""

# 启动后端服务
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  启动后端服务 (端口 8000)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    Set-Location sports-api
    python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
}

Write-Host "[✓] 后端服务启动中..." -ForegroundColor Green
Write-Host "    访问地址: http://localhost:8000" -ForegroundColor Gray
Write-Host "    API文档: http://localhost:8000/docs" -ForegroundColor Gray
Write-Host ""

# 等待后端启动
Write-Host "[提示] 等待后端服务启动 (3秒)..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# 启动前端服务
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  启动前端服务 (端口 5173)" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

$frontendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    Set-Location sports-web
    npm run dev
}

Write-Host "[✓] 前端服务启动中..." -ForegroundColor Green
Write-Host "    访问地址: http://localhost:5173" -ForegroundColor Gray
Write-Host ""

# 等待前端启动
Write-Host "[提示] 等待前端服务启动 (5秒)..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  开发环境启动完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "  前端地址: http://localhost:5173" -ForegroundColor Cyan
Write-Host "  后端地址: http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API文档:  http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "  按任意键打开浏览器..." -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Green

Read-Host

# 打开浏览器
Start-Process "http://localhost:5173"

Write-Host ""
Write-Host "[提示] 服务正在后台运行" -ForegroundColor Yellow
Write-Host "       要停止服务，请按 Ctrl+C 然后输入 'Stop-Job -Job `$backendJob,`$frontendJob'" -ForegroundColor Gray
Write-Host ""

# 等待用户中断
try {
    while ($true) {
        Start-Sleep -Seconds 1
        
        # 检查作业状态
        if ($backendJob.State -eq "Failed" -or $frontendJob.State -eq "Failed") {
            Write-Host "[警告] 某个服务可能已停止" -ForegroundColor Yellow
            break
        }
    }
} catch {
    Write-Host ""
    Write-Host "[提示] 正在停止服务..." -ForegroundColor Yellow
    Stop-Job -Job $backendJob, $frontendJob -ErrorAction SilentlyContinue
    Remove-Job -Job $backendJob, $frontendJob -ErrorAction SilentlyContinue
    Write-Host "[✓] 服务已停止" -ForegroundColor Green
}