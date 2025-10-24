"""
Distributions router for Credit Union Management System
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from typing import List, Optional
from decimal import Decimal
from datetime import date

from app.db import get_db
from app.models import InterestDistribution, Member, MemberBalance, Loan
from app.schemas import (
    InterestDistribution as InterestDistributionSchema,
    InterestDistributionCreate,
    CreditUnionSummary
)

router = APIRouter(prefix="/distributions", tags=["distributions"])


@router.post("/", response_model=InterestDistributionSchema)
def create_distribution(
    distribution: InterestDistributionCreate,
    db: Session = Depends(get_db)
):
    """Create a new interest distribution"""
    # Verify loan exists
    loan = db.query(Loan).filter(Loan.loan_id == distribution.loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Verify member exists
    member = db.query(Member).filter(Member.member_id == distribution.member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    db_distribution = InterestDistribution(**distribution.dict())
    db.add(db_distribution)
    db.commit()
    db.refresh(db_distribution)
    
    return db_distribution


@router.get("/", response_model=List[InterestDistributionSchema])
def get_distributions(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    member_id: Optional[int] = Query(None),
    loan_id: Optional[int] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    is_guarantor_bonus: Optional[bool] = Query(None),
    db: Session = Depends(get_db)
):
    """Get all distributions with optional filtering"""
    query = db.query(InterestDistribution)
    
    if member_id:
        query = query.filter(InterestDistribution.member_id == member_id)
    
    if loan_id:
        query = query.filter(InterestDistribution.loan_id == loan_id)
    
    if start_date:
        query = query.filter(InterestDistribution.distribution_date >= start_date)
    
    if end_date:
        query = query.filter(InterestDistribution.distribution_date <= end_date)
    
    if is_guarantor_bonus is not None:
        query = query.filter(InterestDistribution.is_guarantor_bonus == is_guarantor_bonus)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{dist_id}", response_model=InterestDistributionSchema)
def get_distribution(dist_id: int, db: Session = Depends(get_db)):
    """Get a specific distribution"""
    distribution = db.query(InterestDistribution).filter(
        InterestDistribution.dist_id == dist_id
    ).first()
    
    if not distribution:
        raise HTTPException(status_code=404, detail="Distribution not found")
    
    return distribution


@router.get("/summary/totals")
def get_distribution_totals(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    member_id: Optional[int] = Query(None),
    loan_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """Get distribution totals for a period"""
    query = db.query(InterestDistribution)
    
    if start_date:
        query = query.filter(InterestDistribution.distribution_date >= start_date)
    
    if end_date:
        query = query.filter(InterestDistribution.distribution_date <= end_date)
    
    if member_id:
        query = query.filter(InterestDistribution.member_id == member_id)
    
    if loan_id:
        query = query.filter(InterestDistribution.loan_id == loan_id)
    
    total_base = query.filter(InterestDistribution.is_guarantor_bonus == False).with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    total_bonus = query.filter(InterestDistribution.is_guarantor_bonus == True).with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    total_distributions = query.with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    distribution_count = query.with_entities(
        func.count(InterestDistribution.dist_id)
    ).scalar() or 0
    
    return {
        "total_base_distributions": total_base,
        "total_guarantor_bonuses": total_bonus,
        "total_distributions": total_distributions,
        "distribution_count": distribution_count
    }


@router.get("/summary/by-member/{member_id}")
def get_member_distribution_summary(
    member_id: int,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    """Get distribution summary for a specific member"""
    # Verify member exists
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    query = db.query(InterestDistribution).filter(
        InterestDistribution.member_id == member_id
    )
    
    if start_date:
        query = query.filter(InterestDistribution.distribution_date >= start_date)
    
    if end_date:
        query = query.filter(InterestDistribution.distribution_date <= end_date)
    
    # Get base distributions
    base_distributions = query.filter(InterestDistribution.is_guarantor_bonus == False)
    total_base = base_distributions.with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    # Get guarantor bonuses
    bonus_distributions = query.filter(InterestDistribution.is_guarantor_bonus == True)
    total_bonus = bonus_distributions.with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    # Get total distributions
    total_distributions = query.with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    # Get distribution count
    distribution_count = query.with_entities(
        func.count(InterestDistribution.dist_id)
    ).scalar() or 0
    
    return {
        "member_id": member_id,
        "base_distributions": total_base,
        "guarantor_bonuses": total_bonus,
        "total_distributions": total_distributions,
        "distribution_count": distribution_count
    }


@router.get("/summary/by-loan/{loan_id}")
def get_loan_distribution_summary(
    loan_id: int,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    """Get distribution summary for a specific loan"""
    # Verify loan exists
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    query = db.query(InterestDistribution).filter(
        InterestDistribution.loan_id == loan_id
    )
    
    if start_date:
        query = query.filter(InterestDistribution.distribution_date >= start_date)
    
    if end_date:
        query = query.filter(InterestDistribution.distribution_date <= end_date)
    
    # Get base distributions
    base_distributions = query.filter(InterestDistribution.is_guarantor_bonus == False)
    total_base = base_distributions.with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    # Get guarantor bonuses
    bonus_distributions = query.filter(InterestDistribution.is_guarantor_bonus == True)
    total_bonus = bonus_distributions.with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    # Get total distributions
    total_distributions = query.with_entities(
        func.sum(InterestDistribution.distributed_amount)
    ).scalar() or Decimal('0')
    
    # Get distribution count
    distribution_count = query.with_entities(
        func.count(InterestDistribution.dist_id)
    ).scalar() or 0
    
    return {
        "loan_id": loan_id,
        "base_distributions": total_base,
        "guarantor_bonuses": total_bonus,
        "total_distributions": total_distributions,
        "distribution_count": distribution_count
    }


@router.post("/trigger-monthly")
def trigger_monthly_distribution(db: Session = Depends(get_db)):
    """Manually trigger monthly interest distribution"""
    try:
        # Execute the distribution function
        db.execute(text("SELECT fn_distribute_interest();"))
        db.commit()
        
        return {"message": "Monthly interest distribution completed successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to trigger monthly distribution: {str(e)}"
        )


@router.get("/credit-union/summary", response_model=CreditUnionSummary)
def get_credit_union_summary(db: Session = Depends(get_db)):
    """Get comprehensive credit union summary"""
    # Get member statistics
    total_members = db.query(func.count(Member.member_id)).scalar() or 0
    active_members = db.query(func.count(Member.member_id)).filter(
        Member.is_active == True
    ).scalar() or 0
    
    # Get total balance
    total_balance = db.query(func.sum(MemberBalance.current_balance)).scalar() or Decimal('0')
    
    # Get loan statistics
    total_loans = db.query(func.count(Loan.loan_id)).scalar() or 0
    active_loans = db.query(func.count(Loan.loan_id)).filter(
        Loan.status == 'active'
    ).scalar() or 0
    
    # Get total loan amount
    total_loan_amount = db.query(func.sum(Loan.principal)).filter(
        Loan.status == 'active'
    ).scalar() or Decimal('0')
    
    # Get total interest distributed
    total_interest_distributed = db.query(func.sum(InterestDistribution.distributed_amount)).scalar() or Decimal('0')
    
    return CreditUnionSummary(
        total_members=total_members,
        active_members=active_members,
        total_balance=total_balance,
        total_loans=total_loans,
        active_loans=active_loans,
        total_loan_amount=total_loan_amount,
        total_interest_distributed=total_interest_distributed
    )
