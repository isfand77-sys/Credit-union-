"""
Authentication endpoints
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db
from app.auth import authenticate_user, create_access_token, get_password_hash, get_current_user
from app.schemas_multitenant import LoginRequest, RegisterRequest, AuthResponse, User, Organization
from app.models_multitenant import User as UserModel, Organization as OrganizationModel

router = APIRouter()

@router.post("/login", response_model=AuthResponse)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login user"""
    user = authenticate_user(db, login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Create access token
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(user.user_id)}, expires_delta=access_token_expires
    )
    
    # Get organization
    organization = db.query(OrganizationModel).filter(
        OrganizationModel.org_id == user.org_id
    ).first()
    
    return AuthResponse(
        access_token=access_token,
        token_type="bearer",
        user=User.model_validate(user),
        organization=Organization.model_validate(organization)
    )

@router.post("/register", response_model=AuthResponse)
async def register(
    register_data: RegisterRequest,
    db: Session = Depends(get_db)
):
    """Register new user"""
    # Check if user already exists
    existing_user = db.query(UserModel).filter(UserModel.email == register_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # Check if username already exists
    existing_username = db.query(UserModel).filter(UserModel.username == register_data.email.split('@')[0]).first()
    if existing_username:
        raise HTTPException(
            status_code=400,
            detail="Username already taken"
        )
    
    # Create new user
    hashed_password = get_password_hash(register_data.password)
    user = UserModel(
        username=register_data.email.split('@')[0],
        email=register_data.email,
        password_hash=hashed_password,
        full_name=register_data.full_name,
        role="org_member",  # Default role for registered users
        org_id=register_data.org_id
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create access token
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": str(user.user_id)}, expires_delta=access_token_expires
    )
    
    # Get organization
    organization = db.query(OrganizationModel).filter(
        OrganizationModel.org_id == user.org_id
    ).first()
    
    return AuthResponse(
        access_token=access_token,
        token_type="bearer",
        user=User.model_validate(user),
        organization=Organization.model_validate(organization)
    )

@router.get("/me", response_model=User)
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Get current user information"""
    return current_user

@router.post("/logout")
async def logout():
    """Logout user (client should remove token)"""
    return {"message": "Successfully logged out"}
