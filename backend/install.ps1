# install.ps1 - Windows Installation Script
Write-Host "Installing Government Geospatial Platform..." -ForegroundColor Green

# Check if Docker is running
try {
    docker version > $null 2>&1
} catch {
    Write-Host "❌ Docker is not running. Please start Docker Desktop first." -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "1. Creating Python virtual environment..." -ForegroundColor Yellow
python -m venv venv

# Activate and install
Write-Host "2. Installing Python packages..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
pip install --upgrade pip

# Install requirements
pip install fastapi==0.104.1
pip install uvicorn[standard]==0.24.0
pip install sqlalchemy==2.0.23
pip install asyncpg==0.29.0
pip install python-jose[cryptography]==3.3.0
pip install passlib[bcrypt]==1.7.4
pip install python-dotenv==1.0.0
pip install pydantic-settings==2.1.0
pip install pydantic==2.5.2

Write-Host "✅ Python packages installed" -ForegroundColor Green

# Start PostgreSQL with Docker
Write-Host "3. Starting PostgreSQL with PostGIS..." -ForegroundColor Yellow
docker-compose down
docker-compose up -d

Write-Host "✅ PostgreSQL started on port 5432" -ForegroundColor Green

Write-Host "4. Testing installation..." -ForegroundColor Yellow
python -c "import fastapi; import asyncpg; print('✅ All imports successful')"

Write-Host "`n🚀 Installation Complete!" -ForegroundColor Green
Write-Host "`nNext steps:"
Write-Host "1. Start backend: .\venv\Scripts\Activate.ps1 && uvicorn app.main:app --reload"
Write-Host "2. Visit: http://localhost:8000/docs"