"""Database connection and utilities"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from app.core.config import settings

# Database setup
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Session:
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def init_pgvector():
    """Initialize PGVector database"""
    # Placeholder for PGVector initialization
    pass


async def create_tables():
    """Create database tables"""
    # Placeholder for table creation
    pass