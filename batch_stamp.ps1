# Batch PDF Stamper Script
# This script processes all PDF files in tostamp/ directory and saves stamped versions to stamped/ directory

# Create stamped directory if it doesn't exist
if (!(Test-Path "stamped")) {
    New-Item -ItemType Directory -Path "stamped" -Force
    Write-Host "Created stamped/ directory"
}

# Check if tostamp directory exists
if (!(Test-Path "tostamp")) {
    Write-Host "Error: tostamp/ directory not found!" -ForegroundColor Red
    exit 1
}

# Check if stamp file exists
if (!(Test-Path "stat_stamp.jpg")) {
    Write-Host "Error: stat_stamp.jpg not found!" -ForegroundColor Red
    exit 1
}

# Get all PDF files in tostamp directory
$pdfFiles = Get-ChildItem -Path "tostamp" -Filter "*.pdf"

if ($pdfFiles.Count -eq 0) {
    Write-Host "No PDF files found in tostamp/ directory" -ForegroundColor Yellow
    exit 0
}

Write-Host "Found $($pdfFiles.Count) PDF files to process" -ForegroundColor Green

# Process each PDF file
foreach ($file in $pdfFiles) {
    $inputPath = $file.FullName
    $baseName = [System.IO.Path]::GetFileNameWithoutExtension($file.Name)
    $outputPath = Join-Path "stamped" "$baseName Signed.pdf"
    
    Write-Host "Processing: $($file.Name)" -ForegroundColor Cyan
    
    # Run the Python stamper with specified parameters
    # Arguments: pdf_file stamp_image output_file [options]
    $arguments = @(
        $inputPath,
        "stat_stamp.jpg",
        $outputPath,
        "--position", "bottom-center",
        "--width", "1000",
        "--vpad", "190"
    )
    
    try {
        $result = & python main.py @arguments
        if ($LASTEXITCODE -eq 0) {
            Write-Host "Successfully stamped: $($file.Name)" -ForegroundColor Green
        } else {
            Write-Host "Failed to stamp: $($file.Name)" -ForegroundColor Red
        }
    } catch {
        Write-Host "Error processing $($file.Name): $($_.Exception.Message)" -ForegroundColor Red
    }
}

Write-Host "Batch processing completed!" -ForegroundColor Green
Write-Host "Stamped files saved to: stamped/" -ForegroundColor Green