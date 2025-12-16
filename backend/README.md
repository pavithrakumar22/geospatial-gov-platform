# Backend Setup Guide

Government Geospatial Analytics Platform - Backend API

## Prerequisites

- Python 3.11+
- PostgreSQL (via Docker)
- Docker & Docker Compose

## Quick Start

### 1. Start Database

```powershell
# From project root
cd d:\level-up\geospatial-gov-platform
docker compose up -d postgres
```

Wait 5-10 seconds for PostgreSQL to initialize.

### 2. Create Database

```powershell
docker exec geo_platform_db psql -U postgres -c "CREATE DATABASE geo_platform;"
```

If database already exists, you'll see an error - that's fine.

### 3. Setup Python Environment

```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure Environment

Create `.env` file in backend directory (optional - defaults work):

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/geo_platform
SECRET_KEY=your-secret-key-change-in-production
DEBUG=False
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

### 5. Run Server

```powershell
# From backend directory with venv activated
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Or without activating venv:

```powershell
.\venv\Scripts\uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Verify Setup

- API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health
- OpenAPI spec: http://localhost:8000/openapi.json

## API Endpoints

### Authentication

- `POST /api/auth/login` - Login with email/password
- `POST /api/auth/signup` - Register new user (if implemented)

### Health

- `GET /` - API information
- `GET /health` - Health check

## Database Schema

### Users Table

- `id` (UUID) - Primary key
- `name` (VARCHAR) - User full name
- `email` (VARCHAR) - Unique email
- `password_hash` (VARCHAR) - Bcrypt hashed password
- `role` (ENUM) - ADMIN, ANALYST, or VIEWER
- `created_at` (TIMESTAMP) - Account creation time

## Testing

### Create Test User Manually

```powershell
docker exec -it geo_platform_db psql -U postgres -d geo_platform
```

Then in psql:

```sql
INSERT INTO users (id, name, email, password_hash, role, created_at) 
VALUES (
  gen_random_uuid(), 
  'Admin User', 
  'admin@example.com', 
  '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzVJx8W9Iq', 
  'ADMIN', 
  NOW()
);
```

Password: `admin123`

### Test Login via API Docs

1. Go to http://localhost:8000/docs
2. Click on `/api/auth/login`
3. Click "Try it out"
4. Enter:
   - username: `admin@example.com`
   - password: `admin123`
5. Click "Execute"

## Troubleshooting

### Error: `database "geo_platform" does not exist`

Create the database:

```powershell
docker exec geo_platform_db psql -U postgres -c "CREATE DATABASE geo_platform;"
```

### Error: `No module named 'psycopg2'`

Install psycopg2-binary:

```powershell
.\venv\Scripts\pip install psycopg2-binary==2.9.9
```

### Error: `greenlet library is required`

Your DATABASE_URL has `asyncpg` - change to `psycopg2`:

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/geo_platform
```

### Error: `bcrypt.__about__` warning

Downgrade bcrypt:

```powershell
.\venv\Scripts\pip install "bcrypt==4.0.1"
```

### Port 8000 Already in Use

Kill existing process or use different port:

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Database Connection Refused

Check if PostgreSQL is running:

```powershell
docker ps
```

You should see `geo_platform_db` container. If not, start it:

```powershell
docker compose up -d postgres
```

## Development

### Database Migrations

When you modify models, recreate tables:

```powershell
# Drop all tables (WARNING: data loss)
docker exec geo_platform_db psql -U postgres -d geo_platform -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"

# Restart server to recreate tables
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Add New Dependencies

```powershell
# Install package
.\venv\Scripts\pip install package-name

# Update requirements
.\venv\Scripts\pip freeze > requirements.txt
```

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database connection
│   ├── auth/
│   │   ├── router.py        # Auth endpoints
│   │   ├── jwt.py           # JWT token handling
│   │   ├── hashing.py       # Password hashing
│   │   └── dependencies.py  # Auth dependencies
│   ├── core/
│   │   └── config.py        # Settings
│   ├── models/
│   │   └── user.py          # SQLAlchemy models
│   └── schemas/
│       └── user.py          # Pydantic schemas
├── venv/                    # Virtual environment
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Security Notes

- Change `SECRET_KEY` in production
- Use strong passwords (8+ chars, uppercase, digit)
- Enable HTTPS in production
- Keep dependencies updated
- Never commit `.env` file

## Next Steps

1. Implement signup endpoint
2. Add password reset functionality
3. Create protected API endpoints
4. Add role-based access control
5. Implement refresh tokens
