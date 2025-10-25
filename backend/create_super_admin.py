#!/usr/bin/env python3
"""
Script to create a super admin user
"""
import sys
import os
sys.path.append('/app')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models_multitenant import User, Organization
from app.auth import get_password_hash

# Database connection
DATABASE_URL = "postgresql://credit_union_user:credit_union_password@postgres:5432/credit_union"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_super_admin():
    db = SessionLocal()
    try:
        # Check if super admin already exists
        existing_user = db.query(User).filter(User.role == "super_admin").first()
        if existing_user:
            print("Super admin already exists")
            return
        
        # Get or create default organization
        org = db.query(Organization).filter(Organization.org_id == 1).first()
        if not org:
            org = Organization(
                name="System Administration",
                description="Default system administration organization",
                email="admin@example.com",
                status="active"
            )
            db.add(org)
            db.flush()
        
        # Create super admin user
        password_hash = get_password_hash("admin123")
        super_admin = User(
            username="superadmin",
            email="superadmin@example.com",
            password_hash=password_hash,
            full_name="Super Administrator",
            role="super_admin",
            status="active",
            org_id=org.org_id
        )
        
        db.add(super_admin)
        db.commit()
        print("Super admin created successfully!")
        print(f"Email: superadmin@example.com")
        print(f"Password: admin123")
        
    except Exception as e:
        print(f"Error creating super admin: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_super_admin()


