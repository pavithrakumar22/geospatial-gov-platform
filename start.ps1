# start.ps1 - Windows Start Script
Write-Host "Starting Government Geospatial Platform..." -ForegroundColor Green

Write-Host "1. Starting database services..." -ForegroundColor Yellow
docker-compose up -d postgres redis
Start-Sleep -Seconds 3

Write-Host "2. Starting backend server..." -ForegroundColor Yellow
Start-Job -Name "Backend" -ScriptBlock {
    cd backend
    .\venv\Scripts\Activate.ps1
    uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
}

Write-Host "3. Starting frontend dev server..." -ForegroundColor Yellow
Start-Job -Name "Frontend" -ScriptBlock {
    cd frontend
    npm run dev
}

Start-Sleep -Seconds 5

Write-Host "✅ All services started!" -ForegroundColor Green
Write-Host ""
Write-Host "Access URLs:" -ForegroundColor Cyan
Write-Host "  Frontend:    http://localhost:3000" -ForegroundColor White
Write-Host "  Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "  API Docs:    http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "To stop services, run .\stop.ps1" -ForegroundColor Yellow