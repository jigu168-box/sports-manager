# Frontend file organization script
# Move test files, backup files, and temporary files to bakfile folder

$bakPath = "bakfile"

# Create bakfile folder if it doesn't exist
if (-not (Test-Path $bakPath)) {
    New-Item -ItemType Directory -Path $bakPath -Force | Out-Null
}

Write-Host "Starting frontend file organization..." -ForegroundColor Green

# Define file patterns to archive
$patterns = @(
    # Test files
    "*.test.js",
    "*.test.jsx",
    "*Test.js",
    "*Test.jsx",
    "test-*.js",
    "test-*.jsx",
    
    # Backup files
    "*.backup",
    "*.backup_*",
    
    # V2 temporary files
    "*V2Simple.jsx",
    "*V2Test.js",
    
    # Other temporary files
    "*_Optimized.jsx"
)

$movedCount = 0
$skippedCount = 0

# Function to move files to bakfile
function Move-FilesToBakfile {
    param (
        [string]$SearchPath,
        [string]$Pattern
    )
    
    $files = Get-ChildItem -Path $SearchPath -Filter $Pattern -File -Recurse -ErrorAction SilentlyContinue
    
    foreach ($file in $files) {
        # Skip node_modules and files already in bakfile
        if ($file.FullName -like "*\node_modules\*" -or $file.FullName -like "*\bakfile\*") {
            continue
        }
        
        try {
            # Calculate relative path
            $relativePath = $file.FullName.Replace((Get-Location).Path + "\", "")
            $relativeDir = Split-Path $relativePath -Parent
            
            # Create same directory structure in bakfile
            $destDir = Join-Path $bakPath $relativeDir
            if (-not (Test-Path $destDir)) {
                New-Item -ItemType Directory -Path $destDir -Force | Out-Null
            }
            
            $destPath = Join-Path $destDir $file.Name
            
            # Add timestamp if destination file exists
            if (Test-Path $destPath) {
                $timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
                $nameWithoutExt = [System.IO.Path]::GetFileNameWithoutExtension($file.Name)
                $ext = [System.IO.Path]::GetExtension($file.Name)
                $destPath = Join-Path $destDir "${nameWithoutExt}_${timestamp}${ext}"
            }
            
            Move-Item -Path $file.FullName -Destination $destPath -Force
            Write-Host "  Moved: $relativePath" -ForegroundColor Yellow
            $script:movedCount++
        }
        catch {
            Write-Host "  Skipped: $relativePath (Error: $_)" -ForegroundColor Red
            $script:skippedCount++
        }
    }
}

# Move files matching patterns
foreach ($pattern in $patterns) {
    Move-FilesToBakfile -SearchPath "." -Pattern $pattern
}

# Move specific files from src directory
$specificFiles = @(
    "src\test-auth-import.js",
    "src\TestRedux.jsx",
    "src\SchoolYearManagementDesign.md"
)

foreach ($filePath in $specificFiles) {
    if (Test-Path $filePath) {
        try {
            $file = Get-Item $filePath
            $relativeDir = Split-Path $filePath -Parent
            $destDir = Join-Path $bakPath $relativeDir
            
            if (-not (Test-Path $destDir)) {
                New-Item -ItemType Directory -Path $destDir -Force | Out-Null
            }
            
            $destPath = Join-Path $destDir $file.Name
            Move-Item -Path $file.FullName -Destination $destPath -Force
            Write-Host "  Moved: $filePath" -ForegroundColor Yellow
            $movedCount++
        }
        catch {
            Write-Host "  Skipped: $filePath (Error: $_)" -ForegroundColor Red
            $skippedCount++
        }
    }
}

Write-Host "`nOrganization complete!" -ForegroundColor Green
Write-Host "  Files moved: $movedCount" -ForegroundColor Cyan
Write-Host "  Files skipped: $skippedCount" -ForegroundColor Cyan

# Show core files that were kept
Write-Host "`nCore files kept:" -ForegroundColor Green
$coreFiles = @(
    "src\main.jsx",
    "src\App.jsx",
    "src\index.css",
    "package.json",
    "vite.config.js",
    "index.html"
)

foreach ($file in $coreFiles) {
    if (Test-Path $file) {
        Write-Host "  OK $file" -ForegroundColor Green
    }
}

Write-Host "`nCore directories kept:" -ForegroundColor Green
$coreDirs = @(
    "src\components",
    "src\pages",
    "src\services",
    "src\store",
    "src\utils",
    "src\styles"
)

foreach ($dir in $coreDirs) {
    if (Test-Path $dir) {
        $fileCount = (Get-ChildItem -Path $dir -File -Recurse | Where-Object { $_.FullName -notlike "*\bakfile\*" }).Count
        Write-Host "  OK $dir ($fileCount files)" -ForegroundColor Green
    }
}

Write-Host "`nArchived files location: $bakPath" -ForegroundColor Cyan
Write-Host "Note: Files in bakfile folder can be safely deleted" -ForegroundColor Yellow
