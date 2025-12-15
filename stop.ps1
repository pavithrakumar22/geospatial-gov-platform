# stop.ps1 - Windows Stop Script
Write-Host "Stopping Government Geospatial Platform..." -ForegroundColor Yellow

Write-Host "Stopping Docker services..." -ForegroundColor Yellow
docker-compose down

Write-Host "Stopping backend..." -ForegroundColor Yellow
Get-Job -Name "Backend" -ErrorAction SilentlyContinue | Stop-Job
Get-Job -Name "Backend" -ErrorAction SilentlyContinue | Remove-Job

Write-Host "Stopping frontend..." -ForegroundColor Yellow
Get-Job -Name "Frontend" -ErrorAction SilentlyContinue | Stop-Job
Get-Job -Name "Frontend" -ErrorAction SilentlyContinue | Remove-Job

# Kill any remaining processes
taskkill /F /IM uvicorn.exe /T 2> $null
taskkill /F /IM node.exe /T 2> $null

Write-Host "✅ All services stopped!" -ForegroundColor Green