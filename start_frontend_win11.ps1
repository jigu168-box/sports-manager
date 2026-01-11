# 体育教学辅助系统 - 前端服务启动脚本 (Windows 11 PowerShell版)
param(
    [int]$Port = 5173,
    [int]$TimeoutSeconds = 45,
    [switch]$Force
)

# 设置控制台编码
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$Host.UI.RawUI.WindowTitle = "体育教学辅助系统 - 前端服务 (PowerShell)"

Write-Host ""
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host "                前端服务启动 (Windows 11 PowerShell)            " -ForegroundColor Cyan  
Write-Host "================================================================" -ForegroundColor Cyan
Write-Host ""

# 检查PowerShell版本
$psVersion = $PSVersionTable.PSVersion
Write-Host "[INFO] PowerShell版本: $psVersion" -ForegroundColor Green

# 检查执行策略
$executionPolicy = Get-ExecutionPolicy
Write-Host "[INFO] 执行策略: $executionPolicy" -ForegroundColor Green

if ($executionPolicy -eq "Restricted") {
    Write-Host "[WARN] 执行策略受限，可能影响脚本运行" -ForegroundColor Yellow
    Write-Host "[INFO] 建议运行: Set-ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Yellow
}

# 检查管理员权限
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if ($isAdmin) {
    Write-Host "[INFO] 管理员权限检查通过" -ForegroundColor Green
} else {
    Write-Host "[WARN] 未以管理员身份运行，可能影响端口绑定" -ForegroundColor Yellow
}

# 检查Node.js
Write-Host "[CHECK] 检查Node.js环境..." -ForegroundColor Cyan
try {
    $nodeVersion = node --version
    Write-Host "[INFO] Node.js版本: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Node.js未安装或不可用" -ForegroundColor Red
    Write-Host "[INFO] 请从 https://nodejs.org/ 下载安装Node.js 18+" -ForegroundColor Yellow
    Read-Host "按任意键退出"
    exit 1
}

# 检查npm
Write-Host "[CHECK] 检查npm环境..." -ForegroundColor Cyan
try {
    $npmVersion = npm --version
    Write-Host "[INFO] npm版本: $npmVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] npm不可用" -ForegroundColor Red
    Read-Host "按任意键退出"
    exit 1
}

# 检查项目结构
Write-Host "[CHECK] 检查项目结构..." -ForegroundColor Cyan
$frontendDir = Join-Path $PSScriptRoot "frontend"

if (-not (Test-Path $frontendDir)) {
    Write-Host "[ERROR] frontend目录不存在: $frontendDir" -ForegroundColor Red
    Write-Host "[INFO] 请确保在项目根目录运行此脚本" -ForegroundColor Yellow
    Read-Host "按任意键退出"
    exit 1
}

$packageJsonPath = Join-Path $frontendDir "package.json"
if (-not (Test-Path $packageJsonPath)) {
    Write-Host "[ERROR] package.json不存在" -ForegroundColor Red
    Read-Host "按任意键退出"
    exit 1
}

Write-Host "[INFO] 项目结构检查通过" -ForegroundColor Green

# 切换到frontend目录
Push-Location $frontendDir

try {
    # 检查依赖
    Write-Host "[CHECK] 检查依赖状态..." -ForegroundColor Cyan
    $nodeModulesPath = Join-Path $frontendDir "node_modules"
    
    if (-not (Test-Path $nodeModulesPath)) {
        Write-Host "[INFO] node_modules不存在，开始安装依赖..." -ForegroundColor Yellow
        Write-Host "[INFO] 清理npm缓存..." -ForegroundColor Yellow
        npm cache clean --force | Out-Null
        
        Write-Host "[INFO] 安装依赖包..." -ForegroundColor Yellow
        $installResult = npm install --no-audit --no-fund
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[ERROR] 依赖安装失败" -ForegroundColor Red
            throw "依赖安装失败"
        }
        Write-Host "[INFO] 依赖安装完成" -ForegroundColor Green
    } else {
        Write-Host "[INFO] 检查依赖完整性..." -ForegroundColor Yellow
        $reactCheck = npm list react 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "[WARN] 依赖不完整，重新安装..." -ForegroundColor Yellow
            npm install --no-audit --no-fund | Out-Null
            if ($LASTEXITCODE -ne 0) {
                Write-Host "[ERROR] 依赖重新安装失败" -ForegroundColor Red
                throw "依赖安装失败"
            }
        }
        Write-Host "[INFO] 依赖检查通过" -ForegroundColor Green
    }

    # 检查端口占用
    Write-Host "[CHECK] 检查端口 $Port 状态..." -ForegroundColor Cyan
    $portInUse = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
    
    if ($portInUse) {
        Write-Host "[WARN] 端口 $Port 已被占用" -ForegroundColor Yellow
        if ($Force) {
            Write-Host "[INFO] 强制释放端口..." -ForegroundColor Yellow
            $processes = Get-NetTCPConnection -LocalPort $Port | Select-Object -ExpandProperty OwningProcess -Unique
            foreach ($pid in $processes) {
                try {
                    Stop-Process -Id $pid -Force
                    Write-Host "[INFO] 已终止进程 $pid" -ForegroundColor Green
                } catch {
                    Write-Host "[WARN] 无法终止进程 $pid" -ForegroundColor Yellow
                }
            }
            Start-Sleep -Seconds 2
        } else {
            $Port = 5174  # 使用备用端口
            Write-Host "[INFO] 将使用备用端口 $Port" -ForegroundColor Yellow
        }
    } else {
        Write-Host "[INFO] 端口 $Port 可用" -ForegroundColor Green
    }

    # 启动开发服务器
    Write-Host ""
    Write-Host "[INFO] 启动Vite开发服务器..." -ForegroundColor Cyan
    Write-Host "[INFO] 服务地址: http://localhost:$Port" -ForegroundColor Green
    Write-Host "[INFO] 超时设置: $TimeoutSeconds 秒" -ForegroundColor Green
    Write-Host "[INFO] 按 Ctrl+C 停止服务" -ForegroundColor Green
    Write-Host ""

    # 创建启动监控作业
    $monitorJob = Start-Job -ScriptBlock {
        param($Port, $TimeoutSeconds)
        $startTime = Get-Date
        $timeout = $startTime.AddSeconds($TimeoutSeconds)
        
        while ((Get-Date) -lt $timeout) {
            Start-Sleep -Seconds 1
            $connection = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue
            if ($connection) {
                return @{
                    Status = "Success"
                    Message = "前端服务已启动！访问: http://localhost:$Port"
                }
            }
        }
        
        return @{
            Status = "Timeout"
            Message = "前端服务启动超时！"
        }
    } -ArgumentList $Port, $TimeoutSeconds

    # 启动Vite
    if ($Port -ne 5173) {
        $process = Start-Process -FilePath "npm" -ArgumentList "run", "dev", "--", "--port", $Port -NoNewWindow -PassThru
    } else {
        $process = Start-Process -FilePath "npm" -ArgumentList "run", "dev" -NoNewWindow -PassThru
    }

    # 等待监控结果
    $monitorResult = Receive-Job -Job $monitorJob -Wait
    Remove-Job -Job $monitorJob

    if ($monitorResult.Status -eq "Success") {
        Write-Host "[SUCCESS] $($monitorResult.Message)" -ForegroundColor Green
        Write-Host "[INFO] 按任意键停止服务..." -ForegroundColor Yellow
        Read-Host
    } else {
        Write-Host "[TIMEOUT] $($monitorResult.Message)" -ForegroundColor Red
        Write-Host "[INFO] 请检查错误信息" -ForegroundColor Yellow
    }

} catch {
    Write-Host "[ERROR] 启动过程中发生错误: $($_.Exception.Message)" -ForegroundColor Red
} finally {
    # 清理进程
    Write-Host ""
    Write-Host "[INFO] 正在停止服务..." -ForegroundColor Yellow
    
    # 停止相关Node.js进程
    Get-Process -Name "node" -ErrorAction SilentlyContinue | Where-Object {
        $_.ProcessName -eq "node"
    } | Stop-Process -Force -ErrorAction SilentlyContinue
    
    # 返回原目录
    Pop-Location
    
    Write-Host "[INFO] 前端服务已停止" -ForegroundColor Green
    Write-Host "[INFO] 如需重新启动，请再次运行此脚本" -ForegroundColor Yellow
    
    Start-Sleep -Seconds 2
}