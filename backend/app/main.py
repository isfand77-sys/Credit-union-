"""
Credit Union Management System - FastAPI Application
"""
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
import uvicorn
from datetime import datetime

from app.db import get_db, test_connection, get_database_info
from app.config import settings
from app.routers import members, loans, payments, distributions, reports, auth, organizations

# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="A comprehensive Credit Union Management System backend",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(organizations.router, prefix=settings.API_V1_STR + "/organizations", tags=["Organizations"])
app.include_router(members.router, prefix=settings.API_V1_STR, tags=["Members"])
app.include_router(loans.router, prefix=settings.API_V1_STR, tags=["Loans"])
app.include_router(payments.router, prefix=settings.API_V1_STR, tags=["Payments"])
app.include_router(distributions.router, prefix=settings.API_V1_STR, tags=["Distributions"])
app.include_router(reports.router, prefix=settings.API_V1_STR, tags=["Reports"])


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Credit Union Management System API",
        "version": settings.VERSION,
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "api_prefix": settings.API_V1_STR
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    db_info = get_database_info()
    
    return {
        "status": "healthy" if db_info["connection_status"] == "connected" else "unhealthy",
        "timestamp": datetime.now().isoformat(),
        "database": db_info
    }


@app.get("/database/test")
async def test_database_connection():
    """Test database connection"""
    if test_connection():
        return {"status": "connected", "message": "Database connection successful"}
    else:
        raise HTTPException(status_code=500, detail="Database connection failed")


@app.post("/database/init")
async def initialize_database():
    """Initialize database tables"""
    try:
        from app.db import init_db
        init_db()
        return {"message": "Database initialized successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database initialization failed: {str(e)}")


@app.post("/cron/test")
async def test_interest_distribution(db: Session = Depends(get_db)):
    """Manually trigger interest distribution for testing"""
    try:
        # Execute the distribution function
        db.execute(text("SELECT fn_distribute_interest();"))
        db.commit()
        
        return {"message": "Interest distribution completed successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Interest distribution failed: {str(e)}"
        )


@app.get("/api/v1/status")
async def api_status():
    """API status endpoint"""
    return {
        "api_version": settings.VERSION,
        "project_name": settings.PROJECT_NAME,
        "database_url_configured": bool(settings.DATABASE_URL),
        "supabase_configured": bool(settings.SUPABASE_URL and settings.SUPABASE_KEY),
        "timestamp": datetime.now().isoformat()
    }


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal server error",
            "detail": str(exc),
            "timestamp": datetime.now().isoformat()
        }
    )


# Startup event
@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    print(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}")
    print(f"Database URL: {settings.DATABASE_URL}")
    
    # Test database connection
    if test_connection():
        print("✓ Database connection successful")
    else:
        print("✗ Database connection failed")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    print(f"Shutting down {settings.PROJECT_NAME}")


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
