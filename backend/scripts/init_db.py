"""
Database initialization script
Run this to create tables and seed initial data
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import init_db, SessionLocal
from app.models import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def create_initial_users():
    """Create initial users for testing"""
    db = SessionLocal()
    try:
        # Check if users already exist
        existing_users = db.query(User).count()
        if existing_users > 0:
            print(f"Database already has {existing_users} users. Skipping seed.")
            return
        
        # Create admin user
        admin = User(
            email="admin@gov.example",
            hashed_password=hash_password("admin123"),
            full_name="System Administrator",
            role="admin",
            is_active=True,
            is_superuser=True
        )
        db.add(admin)
        
        # Create analyst user
        analyst = User(
            email="analyst@gov.example",
            hashed_password=hash_password("analyst123"),
            full_name="GIS Analyst",
            role="analyst",
            is_active=True,
            is_superuser=False
        )
        db.add(analyst)
        
        # Create regular user
        user = User(
            email="user@gov.example",
            hashed_password=hash_password("user123"),
            full_name="Regular User",
            role="user",
            is_active=True,
            is_superuser=False
        )
        db.add(user)
        
        db.commit()
        print("✓ Created 3 initial users:")
        print("  - admin@gov.example (admin123)")
        print("  - analyst@gov.example (analyst123)")
        print("  - user@gov.example (user123)")
        
    except Exception as e:
        print(f"Error creating users: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    print("Initializing database...")
    
    # Create tables
    try:
        init_db()
        print("✓ Database tables created successfully")
    except Exception as e:
        print(f"Error creating tables: {e}")
        return
    
    # Create initial users
    create_initial_users()
    
    print("\n✓ Database initialization complete!")

if __name__ == "__main__":
    main()
