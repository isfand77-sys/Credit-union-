"""
Configuration settings for Credit Union Management System
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Database settings
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://username:password@localhost:5432/credit_union")
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
    
    # Application settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-here")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # API settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Credit Union Management System"
    VERSION: str = "1.0.0"
    
    # CORS settings
    BACKEND_CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://localhost:8000",
    ]
    
    # Pagination settings
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # Interest distribution settings
    DEFAULT_GUARANTOR_BONUS_PERCENT: float = 10.0
    MAX_GUARANTOR_BONUS_PERCENT: float = 50.0
    
    # Loan settings
    MIN_LOAN_AMOUNT: float = 100.0
    MAX_LOAN_AMOUNT: float = 1000000.0
    MIN_INTEREST_RATE: float = 0.0
    MAX_INTEREST_RATE: float = 100.0
    
    # Member settings
    MIN_DEPOSIT_AMOUNT: float = 1.0
    MAX_DEPOSIT_AMOUNT: float = 1000000.0


settings = Settings()
