"""
Organization management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db import get_db
from app.schemas_multitenant import (
    Organization, OrganizationCreate, OrganizationUpdate, OrganizationWithStats,
    User, UserCreate, UserUpdate
)
from app.schemas import Member, MemberCreate, MemberUpdate
from app.models_multitenant import Organization as OrganizationModel, User as UserModel
from app.models import Member as MemberModel
from app.auth import get_current_user, require_role

router = APIRouter()

@router.get("/", response_model=List[Organization])
async def get_organizations(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all organizations (super admin only)"""
    if current_user.role != "super_admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    organizations = db.query(OrganizationModel).offset(skip).limit(limit).all()
    return organizations

@router.get("/{org_id}", response_model=Organization)
async def get_organization(
    org_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get organization by ID"""
    # Super admin can access any organization
    # Org admin can only access their own organization
    if current_user.role == "super_admin" or current_user.org_id == org_id:
        organization = db.query(OrganizationModel).filter(OrganizationModel.org_id == org_id).first()
        if not organization:
            raise HTTPException(status_code=404, detail="Organization not found")
        return organization
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

@router.post("/register", response_model=Organization)
async def register_organization(
    organization_data: OrganizationCreate,
    db: Session = Depends(get_db)
):
    """Register new organization (public endpoint)"""
    # Check if organization name already exists
    existing_org = db.query(OrganizationModel).filter(
        OrganizationModel.name == organization_data.name
    ).first()
    if existing_org:
        raise HTTPException(
            status_code=400,
            detail="Organization with this name already exists"
        )
    
    # Create organization
    organization = OrganizationModel(
        name=organization_data.name,
        description=organization_data.description,
        address=organization_data.address,
        phone=organization_data.phone,
        email=organization_data.email,
        website=organization_data.website
    )
    db.add(organization)
    db.flush()  # Get the org_id
    
    # Create admin user for the organization
    from app.auth import get_password_hash
    admin_user = UserModel(
        username=organization_data.admin_email.split('@')[0],
        email=organization_data.admin_email,
        password_hash=get_password_hash(organization_data.admin_password),
        full_name=organization_data.admin_full_name,
        role="org_admin",
        org_id=organization.org_id
    )
    db.add(admin_user)
    db.commit()
    db.refresh(organization)
    
    return organization

@router.post("/", response_model=Organization)
async def create_organization(
    organization_data: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("super_admin"))
):
    """Create new organization with admin user"""
    # Check if organization name already exists
    existing_org = db.query(OrganizationModel).filter(
        OrganizationModel.name == organization_data.name
    ).first()
    if existing_org:
        raise HTTPException(
            status_code=400,
            detail="Organization with this name already exists"
        )
    
    # Create organization
    organization = OrganizationModel(
        name=organization_data.name,
        description=organization_data.description,
        address=organization_data.address,
        phone=organization_data.phone,
        email=organization_data.email,
        website=organization_data.website
    )
    db.add(organization)
    db.flush()  # Get the org_id
    
    # Create admin user for the organization
    from app.auth import get_password_hash
    admin_user = UserModel(
        username=organization_data.admin_email.split('@')[0],
        email=organization_data.admin_email,
        password_hash=get_password_hash(organization_data.admin_password),
        full_name=organization_data.admin_full_name,
        role="org_admin",
        org_id=organization.org_id
    )
    db.add(admin_user)
    db.commit()
    db.refresh(organization)
    
    return organization

@router.put("/{org_id}", response_model=Organization)
async def update_organization(
    org_id: int,
    organization_data: OrganizationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update organization"""
    # Super admin can update any organization
    # Org admin can only update their own organization
    if current_user.role == "super_admin" or current_user.org_id == org_id:
        organization = db.query(OrganizationModel).filter(OrganizationModel.org_id == org_id).first()
        if not organization:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        # Update fields
        for field, value in organization_data.dict(exclude_unset=True).items():
            setattr(organization, field, value)
        
        db.commit()
        db.refresh(organization)
        return organization
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )

@router.delete("/{org_id}")
async def delete_organization(
    org_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("super_admin"))
):
    """Delete organization (super admin only)"""
    organization = db.query(OrganizationModel).filter(OrganizationModel.org_id == org_id).first()
    if not organization:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    db.delete(organization)
    db.commit()
    return {"message": "Organization deleted successfully"}

@router.get("/{org_id}/stats", response_model=OrganizationWithStats)
async def get_organization_stats(
    org_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get organization statistics"""
    # Super admin can access any organization
    # Org admin can only access their own organization
    if current_user.role == "super_admin" or current_user.org_id == org_id:
        organization = db.query(OrganizationModel).filter(OrganizationModel.org_id == org_id).first()
        if not organization:
            raise HTTPException(status_code=404, detail="Organization not found")
        
        # Calculate stats
        total_members = db.query(MemberModel).filter(MemberModel.org_id == org_id).count()
        active_members = db.query(MemberModel).filter(
            MemberModel.org_id == org_id,
            MemberModel.is_active == True
        ).count()
        
        # Add more stats as needed
        stats = OrganizationWithStats(
            **organization.__dict__,
            total_members=total_members,
            active_members=active_members,
            total_loans=0,  # Implement loan counting
            active_loans=0,  # Implement active loan counting
            total_balance=0  # Implement balance calculation
        )
        return stats
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
