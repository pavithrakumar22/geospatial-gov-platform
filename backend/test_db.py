import sys
sys.path.append(".")

from app.core.config import settings
from sqlalchemy import create_engine, text

print("Testing database connection...")
print(f"Database URL: {settings.DATABASE_URL}")

try:
    # Create engine
    engine = create_engine(settings.DATABASE_URL)
    
    # Test connection
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version()"))
        version = result.scalar()
        print(f"✅ PostgreSQL connected: {version}")
        
        # Check PostGIS extension
        result = conn.execute(text("SELECT PostGIS_version()"))
        postgis_version = result.scalar()
        print(f"✅ PostGIS available: {postgis_version}")
        
except Exception as e:
    print(f"❌ Database connection failed: {e}")
    sys.exit(1)