from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    database_url: str = "postgresql://tasker_user:tasker_password@postgres:5432/tasker_db"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from environment variables


settings = Settings()

# Use test database URL if TESTING is set
if os.getenv("TESTING"):
    test_db_url = os.getenv("TEST_DATABASE_URL", "postgresql://tasker_user:tasker_password@localhost:5432/tasker_test_db")
    settings.database_url = test_db_url

# Create engine with connection pool settings to handle connection timeouts
engine = create_engine(
    settings.database_url,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,  # Verify connections before using them
    pool_recycle=3600,   # Recycle connections after 1 hour
    echo=False
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

