# 整理sports-api文件夹脚本
# 将测试文件、备份文件、临时脚本等移动到bakfile文件夹

$bakPath = "bakfile"

# 确保bakfile文件夹存在
if (-not (Test-Path $bakPath)) {
    New-Item -ItemType Directory -Path $bakPath -Force | Out-Null
}

Write-Host "开始整理文件..." -ForegroundColor Green

# 定义需要归档的文件模式
$patterns = @(
    # 测试文件
    "test_*.py",
    "*_test.py",
    
    # 备份文件
    "*.backup",
    "*.backup_*",
    "*_backup_*.py",
    
    # 临时/调试文件
    "simple_*.py",
    "debug_*.py",
    "demo_*.py",
    "diagnose*.py",
    "direct_*.py",
    "minimal_*.py",
    
    # 数据库维护脚本
    "check_*.py",
    "fix_*.py",
    "create_*.py",
    "add_*.py",
    "migrate_*.py",
    "analyze_*.py",
    "init_*.py",
    "import_*.py",
    
    # 其他临时文件
    "*.md.backup_*",
    "*.py.backup_*"
)

$movedCount = 0
$skippedCount = 0

foreach ($pattern in $patterns) {
    $files = Get-ChildItem -Path "." -Filter $pattern -File -ErrorAction SilentlyContinue
    
    foreach ($file in $files) {
        # 跳过已经在bakfile中的文件
        if ($file.FullName -like "*\bakfile\*") {
            continue
        }
        
        try {
            $destPath = Join-Path $bakPath $file.Name
            
            # 如果目标文件已存在，添加时间戳
            if (Test-Path $destPath) {
                $timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
                $nameWithoutExt = [System.IO.Path]::GetFileNameWithoutExtension($file.Name)
                $ext = [System.IO.Path]::GetExtension($file.Name)
                $destPath = Join-Path $bakPath "${nameWithoutExt}_${timestamp}${ext}"
            }
            
            Move-Item -Path $file.FullName -Destination $destPath -Force
            Write-Host "  移动: $($file.Name)" -ForegroundColor Yellow
            $movedCount++
        }
        catch {
            Write-Host "  跳过: $($file.Name) (错误: $_)" -ForegroundColor Red
            $skippedCount++
        }
    }
}

Write-Host "`n整理完成!" -ForegroundColor Green
Write-Host "  移动文件数: $movedCount" -ForegroundColor Cyan
Write-Host "  跳过文件数: $skippedCount" -ForegroundColor Cyan

# 显示保留的主要文件
Write-Host "`n保留的主要文件:" -ForegroundColor Green
$mainFiles = @(
    "complete_server.py",
    "main.py",
    "models.py",
    "schemas.py",
    "crud.py",
    "auth.py",
    "database.py",
    "config.py",
    "scoring_rules.py"
)

foreach ($file in $mainFiles) {
    if (Test-Path $file) {
        Write-Host "  ✓ $file" -ForegroundColor Green
    }
}

Write-Host "`n归档文件位置: $bakPath" -ForegroundColor Cyan
