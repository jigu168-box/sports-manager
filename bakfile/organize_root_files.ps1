# Root directory file organization script
# Move non-essential files to bakfile folder

$bakPath = "bakfile"

# Create bakfile folder if it doesn't exist
if (-not (Test-Path $bakPath)) {
    New-Item -ItemType Directory -Path $bakPath -Force | Out-Null
}

Write-Host "Starting root directory organization..." -ForegroundColor Green

$movedCount = 0
$skippedCount = 0

# Define files to archive by category
$filesToArchive = @{
    # Test and debug files
    "test_debug" = @(
        "check_all_grades.py",
        "check_db_grades.py",
        "check_jsx_syntax.js",
        "check_project_errors.py",
        "check_v2_state.js",
        "debug_api_test.html",
        "debug_v2_auth_state.html",
        "diagnose_api_issue.py",
        "quick_test.js",
        "test_api_endpoint.py",
        "test_backend_simple.py",
        "test_chinese_sort.py",
        "test_login.html",
        "test_real_data_sort.py",
        "test_scoring_api.py",
        "test_v2_system_integration_complete.py",
        "verify_scoring_data.py"
    )
    
    # Database maintenance scripts
    "db_maintenance" = @(
        "add_all_grades_complete.py",
        "add_sports_teacher_field.py",
        "create_missing_classes_v1.py",
        "create_segment_tables.sql",
        "database_cleanup_analysis.py",
        "database_merge_and_cleanup.py",
        "import_scoring_tables.py",
        "COMPLETE_DATA_CONSISTENCY_REPORT.py"
    )
    
    # Migration and analysis tools
    "migration_tools" = @(
        "automated_folder_renamer.py",
        "auto_assign_classrooms.py",
        "count_files.py",
        "discover_all_v2_features.py",
        "fix_test_items_official.py",
        "fix_versions.py",
        "folder_rename_analyzer.py",
        "frontend_v2_migration_tool.py",
        "migration_manager.py",
        "scan_v1_v2_references.py",
        "student_class_relationship_analysis_report.py",
        "system_status_monitor.py"
    )
    
    # Old startup scripts (replaced by start_services_8000.bat)
    "old_startup" = @(
        "start_backend_8002.py",
        "start_correct_server.py",
        "start_correct_server_intelligent.py",
        "start_dev_server.py",
        "start_all_services.bat"
    )
    
    # Fix and troubleshooting batch files
    "fix_scripts" = @(
        "fix_and_restart.bat",
        "fix_frontend_cache.bat",
        "quick_start_test_config.bat"
    )
    
    # Old documentation and reports
    "old_docs" = @(
        "422_ERROR_FIX.md",
        "DEBUG_IMPORT.md",
        "FINAL_FIX_SUMMARY.md",
        "FINAL_IMPORT_FIX.md",
        "fix_process_error.md",
        "FIX_SCORE_IMPORT_ISSUE.md",
        "IMPORT_FIX_SUMMARY.md",
        "QUICK_FIX.md",
        "QUICK_FIX_GUIDE.md",
        "STUDENT_NO_MATCH_DEBUG.md",
        "TEST_IMPORT_FIX.md",
        "test_items_summary.md",
        "test_system.md",
        "frontend_diagnosis_win11.txt",
        "login_diagnosis_result.json",
        "path_update_report_20260113_144145.txt",
        "v2_performance_optimization_report_20260112_230256.json",
        "v2_upgrade_report_20260112_234828.json"
    )
    
    # Old database files
    "old_db" = @(
        "sports_teaching.db.old"
    )
}

# Function to move files
function Move-FileToArchive {
    param (
        [string]$FileName,
        [string]$Category
    )
    
    if (Test-Path $FileName) {
        try {
            # Create category subdirectory in bakfile
            $destDir = Join-Path $bakPath $Category
            if (-not (Test-Path $destDir)) {
                New-Item -ItemType Directory -Path $destDir -Force | Out-Null
            }
            
            $destPath = Join-Path $destDir $FileName
            
            # Add timestamp if file exists
            if (Test-Path $destPath) {
                $timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
                $nameWithoutExt = [System.IO.Path]::GetFileNameWithoutExtension($FileName)
                $ext = [System.IO.Path]::GetExtension($FileName)
                $destPath = Join-Path $destDir "${nameWithoutExt}_${timestamp}${ext}"
            }
            
            Move-Item -Path $FileName -Destination $destPath -Force
            Write-Host "  Moved [$Category]: $FileName" -ForegroundColor Yellow
            $script:movedCount++
        }
        catch {
            Write-Host "  Skipped: $FileName (Error: $_)" -ForegroundColor Red
            $script:skippedCount++
        }
    }
}

# Move files by category
foreach ($category in $filesToArchive.Keys) {
    Write-Host "`nProcessing category: $category" -ForegroundColor Cyan
    foreach ($file in $filesToArchive[$category]) {
        Move-FileToArchive -FileName $file -Category $category
    }
}

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "Organization complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Files moved: $movedCount" -ForegroundColor Cyan
Write-Host "  Files skipped: $skippedCount" -ForegroundColor Cyan

# Show files that should be kept
Write-Host "`n========================================" -ForegroundColor Green
Write-Host "Core files kept in root directory:" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

$coreFiles = @{
    "Configuration" = @(
        ".env",
        ".env.example",
        ".gitignore",
        "docker-compose.yml",
        "docker-compose.development.yml",
        "docker-compose.production.yml"
    )
    "Database" = @(
        "sports_teaching.db"
    )
    "Startup" = @(
        "start_services_8000.bat",
        "deploy.sh"
    )
    "Documentation" = @(
        "README.md",
        "README_PRODUCTION.md",
        "README_QUICK_START.md",
        "README_TEST_ITEM_CONFIG.md",
        "README_TROUBLESHOOTING_TOOLS.md",
        "BACKEND_CLEANUP_SUMMARY.md",
        "FRONTEND_CLEANUP_SUMMARY.md",
        "PROJECT_CLEANUP_COMPLETE.md",
        "PORT_CHANGE_8000.md",
        "SCORING_IMPLEMENTATION.md",
        "SCORING_SYSTEM_COMPLETE.md",
        "IMPLEMENTATION_SUMMARY.md",
        "MIGRATION_TOOLS_README.md",
        "SCRIPTS_README.md",
        "PRODUCTION_DEPLOYMENT.md",
        "PRODUCTION_READY_TODO.md",
        "production-checklist.md",
        "TROUBLESHOOTING.md",
        "TEST_ITEM_CONFIG_GUIDE.md"
    )
    "Design Docs" = @(
        "体育教学辅助网站技术框架.md",
        "体育教学辅助系统前端框架.md",
        "体育课考勤管理系统结构设计.md",
        "导入功能测试指南.md",
        "组织架构.txt"
    )
    "Templates" = @(
        "国家标准导入导出体测成绩模板.xlsx"
    )
}

foreach ($category in $coreFiles.Keys) {
    Write-Host "`n$category Files:" -ForegroundColor Cyan
    foreach ($file in $coreFiles[$category]) {
        if (Test-Path $file) {
            Write-Host "  OK $file" -ForegroundColor Green
        } else {
            Write-Host "  MISSING $file" -ForegroundColor Red
        }
    }
}

Write-Host "`n========================================" -ForegroundColor Green
Write-Host "Core directories:" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green

$coreDirs = @(
    "sports-api",
    "sports-web",
    "backend",
    "database",
    "scripts",
    "monitoring",
    "nginx",
    "start-bat",
    "导入导出",
    "国家学生体质健康标准"
)

foreach ($dir in $coreDirs) {
    if (Test-Path $dir) {
        Write-Host "  OK $dir/" -ForegroundColor Green
    }
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "Archived files location: $bakPath" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "`nArchive structure:" -ForegroundColor Yellow
Write-Host "  bakfile/" -ForegroundColor White
Write-Host "    test_debug/       - Test and debug files" -ForegroundColor White
Write-Host "    db_maintenance/   - Database maintenance scripts" -ForegroundColor White
Write-Host "    migration_tools/  - Migration and analysis tools" -ForegroundColor White
Write-Host "    old_startup/      - Old startup scripts" -ForegroundColor White
Write-Host "    fix_scripts/      - Fix and troubleshooting scripts" -ForegroundColor White
Write-Host "    old_docs/         - Old documentation and reports" -ForegroundColor White
Write-Host "    old_db/           - Old database files" -ForegroundColor White

Write-Host "`nNote: Files in bakfile folder can be safely deleted after verification" -ForegroundColor Yellow
