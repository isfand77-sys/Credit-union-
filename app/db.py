"""
Database connection and session management
"""
import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from dotenv import load_dotenv

load_dotenv()

# Database URL from environment variables
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://username:password@localhost:5432/credit_union")

# Create engine
engine = create_engine(
    DATABASE_URL,
    poolclass=StaticPool,
    pool_pre_ping=True,
    echo=False  # Set to True for SQL query logging
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db() -> Session:
    """
    Dependency to get database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize database tables
    """
    from app.models import Base
    Base.metadata.create_all(bind=engine)


def execute_sql_file(file_path: str):
    """
    Execute SQL file for migrations
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        sql_content = file.read()
    
    with engine.connect() as connection:
        # Split SQL content by semicolon and execute each statement
        statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
        for statement in statements:
            if statement:
                connection.execute(text(statement))
        connection.commit()


def test_connection():
    """
    Test database connection
    """
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False


def get_database_info():
    """
    Get database information
    """
    try:
        with engine.connect() as connection:
            # Get database version
            version_result = connection.execute(text("SELECT version()"))
            version = version_result.fetchone()[0]
            
            # Get current database name
            db_result = connection.execute(text("SELECT current_database()"))
            db_name = db_result.fetchone()[0]
            
            return {
                "database_name": db_name,
                "version": version,
                "connection_status": "connected"
            }
    except Exception as e:
        return {
            "connection_status": "failed",
            "error": str(e)
        }
