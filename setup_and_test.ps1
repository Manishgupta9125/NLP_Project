# Setup and Test Script for NLP Query Engine
# This script sets up the backend, seeds the database, and runs tests

Write-Host "🚀 NLP Query Engine - Setup and Test" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Navigate to backend directory
Set-Location -Path "backend"

Write-Host "📦 Step 1: Creating Python virtual environment..." -ForegroundColor Yellow
python -m venv venv

Write-Host "✅ Virtual environment created" -ForegroundColor Green
Write-Host ""

Write-Host "📥 Step 2: Installing Python dependencies..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt --quiet

Write-Host "✅ Dependencies installed" -ForegroundColor Green
Write-Host ""

Write-Host "🌱 Step 3: Seeding demo database..." -ForegroundColor Yellow
python seed_demo_db.py

Write-Host "✅ Database seeded" -ForegroundColor Green
Write-Host ""

Write-Host "🧪 Step 4: Running automated tests..." -ForegroundColor Yellow
Write-Host "Setting FAST_TEST=1 to skip heavy model downloads..." -ForegroundColor Gray
$env:FAST_TEST = "1"

pytest test_api.py -v -s

Write-Host ""
Write-Host "✅ Tests completed!" -ForegroundColor Green
Write-Host ""

Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "1. Start backend: uvicorn main:app --reload" -ForegroundColor White
Write-Host "2. In new terminal: cd frontend, npm install, npm start" -ForegroundColor White
Write-Host "3. Open browser to http://localhost:3000" -ForegroundColor White
Write-Host ""
