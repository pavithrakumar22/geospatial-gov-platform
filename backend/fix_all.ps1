# fix_all.ps1 - Fix All Issues at Once
Write-Host "Fixing Government Geospatial Platform..." -ForegroundColor Green

# 1. Stop any running services
Write-Host "1. Stopping services..." -ForegroundColor Yellow
docker-compose down
taskkill /F /IM uvicorn.exe /T 2> $null

# 2. Start database
Write-Host "2. Starting PostgreSQL..." -ForegroundColor Yellow
docker-compose up -d
Start-Sleep -Seconds 5

# 3. Fix bcrypt issue
Write-Host "3. Fixing bcrypt..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1
pip uninstall -y bcrypt passlib
pip install bcrypt==4.1.2 passlib[bcrypt]==1.7.4

# 4. Create fixed files
Write-Host "4. Creating fixed files..." -ForegroundColor Yellow

# Create fixed hashing.py
$hashing_py = @'
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    # Trim password if longer than 72 bytes (bcrypt limit)
    if len(plain_password) > 72:
        plain_password = plain_password[:72]
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Generate password hash"""
    # Trim password if longer than 72 bytes (bcrypt limit)
    if len(password) > 72:
        password = password[:72]
    return pwd_context.hash(password)
'@
Set-Content -Path "app\auth\hashing.py" -Value $hashing_py

# Create fixed main.py
$main_py = @'
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.database import engine, Base
from app.auth.router import router as auth_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events"""
    # Create database tables
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created")
    yield
    # Shutdown cleanup if needed
    print("🛑 Application shutting down")

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/api/auth")

@app.get("/")
async def root():
    return {
        "message": "Government Geospatial Platform API",
        "version": settings.VERSION,
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "auth-api"}
'@
Set-Content -Path "app\main.py" -Value $main_py

# Create fixed .env
$env_content = @'
DEBUG=True
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/geo_platform
'@
Set-Content -Path ".env" -Value $env_content

# 5. Test the setup
Write-Host "5. Testing setup..." -ForegroundColor Yellow
python -c "import bcrypt; print('✅ bcrypt version:', bcrypt.__version__)"
python -c "from app.auth.hashing import get_password_hash; print('✅ Hashing works:', get_password_hash('test123')[:20] + '...')"

Write-Host "`n✅ All fixes applied!" -ForegroundColor Green
Write-Host "`nStart the server: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor Cyan