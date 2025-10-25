"""
Members router for Credit Union Management System
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from typing import List, Optional
from decimal import Decimal

from app.db import get_db
from app.models import Member, MemberBalance, Fund, InterestDistribution, Guarantee
from app.schemas import (
    Member as MemberSchema,
    MemberCreate,
    MemberUpdate,
    MemberWithBalance,
    MemberSummary,
    Fund as FundSchema,
    FundCreate,
    FundUpdate,
    MemberBalance as MemberBalanceSchema
)

router = APIRouter(prefix="/members", tags=["members"])


@router.post("/", response_model=MemberSchema)
def create_member(member: MemberCreate, db: Session = Depends(get_db)):
    """Create a new member"""
    db_member = Member(**member.dict())
    db.add(db_member)
    db.commit()
    db.refresh(db_member)
    
    # Initialize member balance
    member_balance = MemberBalance(member_id=db_member.member_id, current_balance=0)
    db.add(member_balance)
    db.commit()
    
    return db_member


@router.get("/", response_model=List[MemberSchema])
def get_members(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    active_only: bool = Query(True),
    db: Session = Depends(get_db)
):
    """Get all members with pagination"""
    query = db.query(Member)
    
    if active_only:
        query = query.filter(Member.is_active == True)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{member_id}", response_model=MemberWithBalance)
def get_member(member_id: int, db: Session = Depends(get_db)):
    """Get a specific member with balance information"""
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Get member balance
    balance = db.query(MemberBalance).filter(MemberBalance.member_id == member_id).first()
    
    # Get total distributions
    total_distributions = db.query(func.sum(InterestDistribution.distributed_amount)).filter(
        InterestDistribution.member_id == member_id
    ).scalar() or Decimal('0')
    
    member_dict = member.__dict__.copy()
    member_dict['member_balance'] = balance
    member_dict['total_distributions'] = total_distributions
    
    return member_dict


@router.put("/{member_id}", response_model=MemberSchema)
def update_member(member_id: int, member_update: MemberUpdate, db: Session = Depends(get_db)):
    """Update a member"""
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    update_data = member_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(member, field, value)
    
    db.commit()
    db.refresh(member)
    return member


@router.delete("/{member_id}")
def delete_member(member_id: int, db: Session = Depends(get_db)):
    """Delete a member (soft delete by setting is_active to False)"""
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    member.is_active = False
    db.commit()
    return {"message": "Member deactivated successfully"}


@router.get("/{member_id}/summary", response_model=MemberSummary)
def get_member_summary(member_id: int, db: Session = Depends(get_db)):
    """Get comprehensive member summary"""
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Get current balance
    balance = db.query(MemberBalance).filter(MemberBalance.member_id == member_id).first()
    current_balance = balance.current_balance if balance else Decimal('0')
    
    # Get total deposits and withdrawals
    deposits = db.query(func.sum(Fund.amount)).filter(
        Fund.member_id == member_id,
        Fund.withdrawal_date.is_(None)
    ).scalar() or Decimal('0')
    
    withdrawals = db.query(func.sum(Fund.amount)).filter(
        Fund.member_id == member_id,
        Fund.withdrawal_date.isnot(None)
    ).scalar() or Decimal('0')
    
    # Get total distributions
    total_distributions = db.query(func.sum(InterestDistribution.distributed_amount)).filter(
        InterestDistribution.member_id == member_id
    ).scalar() or Decimal('0')
    
    # Get loans as guarantor
    loans_as_guarantor = db.query(func.count(Guarantee.guarantee_id)).filter(
        Guarantee.guarantor_id == member_id
    ).scalar() or 0
    
    # Get active guarantees
    active_guarantees = db.query(func.count(Guarantee.guarantee_id)).join(
        Guarantee.loan
    ).filter(
        Guarantee.guarantor_id == member_id,
        Guarantee.loan.has(status='active')
    ).scalar() or 0
    
    return MemberSummary(
        member=member,
        current_balance=current_balance,
        total_deposits=deposits,
        total_withdrawals=withdrawals,
        total_distributions=total_distributions,
        loans_as_guarantor=loans_as_guarantor,
        active_guarantees=active_guarantees
    )


# Fund management endpoints
@router.post("/{member_id}/funds", response_model=FundSchema)
def add_fund(member_id: int, fund: FundCreate, db: Session = Depends(get_db)):
    """Add a fund (deposit) for a member"""
    # Verify member exists
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    fund_data = fund.dict()
    fund_data['member_id'] = member_id
    
    db_fund = Fund(**fund_data)
    db.add(db_fund)
    db.commit()
    db.refresh(db_fund)
    
    return db_fund


@router.get("/{member_id}/funds", response_model=List[FundSchema])
def get_member_funds(
    member_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all funds for a member"""
    return db.query(Fund).filter(Fund.member_id == member_id).offset(skip).limit(limit).all()


@router.put("/{member_id}/funds/{fund_id}", response_model=FundSchema)
def update_fund(
    member_id: int,
    fund_id: int,
    fund_update: FundUpdate,
    db: Session = Depends(get_db)
):
    """Update a fund (e.g., mark as withdrawn)"""
    fund = db.query(Fund).filter(
        Fund.fund_id == fund_id,
        Fund.member_id == member_id
    ).first()
    
    if not fund:
        raise HTTPException(status_code=404, detail="Fund not found")
    
    update_data = fund_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(fund, field, value)
    
    db.commit()
    db.refresh(fund)
    return fund


@router.get("/{member_id}/balance", response_model=MemberBalanceSchema)
def get_member_balance(member_id: int, db: Session = Depends(get_db)):
    """Get current balance for a member"""
    balance = db.query(MemberBalance).filter(MemberBalance.member_id == member_id).first()
    if not balance:
        raise HTTPException(status_code=404, detail="Member balance not found")
    
    return balance
