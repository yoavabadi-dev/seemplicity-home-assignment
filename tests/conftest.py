import pytest
import logging
import os
from typing import Generator

# Set TESTING environment variable BEFORE any imports so tasks execute synchronously
# and app.database uses test database URL
os.environ["TESTING"] = "1"

# Set test database URL before importing app.database so it picks it up
TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL", "postgresql://tasker_user:tasker_password@localhost:5432/tasker_test_db")
os.environ["TEST_DATABASE_URL"] = TEST_DATABASE_URL

from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from app.database import Base, get_db, engine, SessionLocal  # noqa: E402
from app.main import app  # noqa: E402

logger = logging.getLogger(__name__)

# Create database if it doesn't exist
def create_test_database() -> None:
    """Create test database if it doesn't exist"""
    # Connect to default postgres database to create test database
    admin_url = TEST_DATABASE_URL.rsplit('/', 1)[0] + '/postgres'
    try:
        admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
        with admin_engine.connect() as conn:
            # Check if database exists
            result = conn.execute(text(
                "SELECT 1 FROM pg_database WHERE datname = 'tasker_test_db'"
            ))
            if not result.fetchone():
                conn.execute(text("CREATE DATABASE tasker_test_db"))
        admin_engine.dispose()
    except Exception as e:
        # If we can't create the database, tests will fail with a clear error
        logger.warning(f"Could not create test database: {e}")
        logger.warning("Make sure PostgreSQL is running and credentials are correct")

# Try to create database (ignore errors if it already exists or can't connect)
try:
    create_test_database()
except Exception:
    pass  # Database might already exist or PostgreSQL might not be running


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """Create a fresh database for each test using the app's engine"""
    # Import models to ensure they're registered with Base.metadata
    from app.models import Task  # noqa: F401
    
    # Create tables using the app's engine (shared by both tests and Celery tasks)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        # Drop tables using the app's engine
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Create a test client with database override"""
    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

