# setup.ps1 - Windows Setup Script
Write-Host "🚀 Setting up Government Geospatial Platform..." -ForegroundColor Green

# Check if Docker is running
try {
    docker version > $null 2>&1
} catch {
    Write-Host "❌ Docker is not running. Please start Docker Desktop first." -ForegroundColor Red
    exit 1
}

Write-Host "1. Creating Python virtual environment..."
cd backend
python -m venv venv
Write-Host "✅ Python virtual environment created" -ForegroundColor Green

Write-Host "2. Installing Python dependencies..."
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Write-Host "✅ Python dependencies installed" -ForegroundColor Green

cd ..
Write-Host "3. Installing Node.js dependencies..."
cd frontend
npm install
Write-Host "✅ Node.js dependencies installed" -ForegroundColor Green

cd ..
Write-Host "4. Starting database services..."
docker-compose up -d postgres redis
Write-Host "✅ Database services started" -ForegroundColor Green

Write-Host "5. Waiting for database to be ready..."
Start-Sleep -Seconds 10

Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:"
Write-Host "  - Run .\start.ps1 to start all services"
Write-Host "  - Visit http://localhost:3000 for frontend"
Write-Host "  - Visit http://localhost:8000/docs for backend API docs"
Write-Host "  - Run .\stop.ps1 to stop all services"