"""
Reports router for Credit Union Management System
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, text, and_, or_
from typing import List, Optional, Dict, Any
from decimal import Decimal
from datetime import date, datetime

from app.db import get_db
from app.models import (
    Member, MemberBalance, Fund, Loan, LoanPayment, 
    InterestDistribution, Guarantee, CashTransaction
)
from app.schemas import CreditUnionSummary

router = APIRouter(prefix="/reports", tags=["reports"])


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


@router.get("/members/balances")
def get_member_balances_report(
    active_only: bool = Query(True),
    min_balance: Optional[Decimal] = Query(None),
    max_balance: Optional[Decimal] = Query(None),
    db: Session = Depends(get_db)
):
    """Get member balances report"""
    query = db.query(Member, MemberBalance).join(
        MemberBalance, Member.member_id == MemberBalance.member_id
    )
    
    if active_only:
        query = query.filter(Member.is_active == True)
    
    if min_balance is not None:
        query = query.filter(MemberBalance.current_balance >= min_balance)
    
    if max_balance is not None:
        query = query.filter(MemberBalance.current_balance <= max_balance)
    
    results = query.all()
    
    return [
        {
            "member_id": member.member_id,
            "full_name": member.full_name,
            "is_active": member.is_active,
            "current_balance": balance.current_balance,
            "updated_at": balance.updated_at
        }
        for member, balance in results
    ]


@router.get("/loans/performance")
def get_loans_performance_report(
    status: Optional[str] = Query(None),
    borrower_type: Optional[str] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    """Get loans performance report"""
    query = db.query(Loan)
    
    if status:
        query = query.filter(Loan.status == status)
    
    if borrower_type:
        query = query.filter(Loan.borrower_type == borrower_type)
    
    if start_date:
        query = query.filter(Loan.start_date >= start_date)
    
    if end_date:
        query = query.filter(Loan.end_date <= end_date)
    
    loans = query.all()
    
    results = []
    for loan in loans:
        # Get payment totals
        total_principal_paid = db.query(func.sum(LoanPayment.principal_paid)).filter(
            LoanPayment.loan_id == loan.loan_id
        ).scalar() or Decimal('0')
        
        total_interest_paid = db.query(func.sum(LoanPayment.interest_paid)).filter(
            LoanPayment.loan_id == loan.loan_id
        ).scalar() or Decimal('0')
        
        # Get guarantor count
        guarantor_count = db.query(func.count(Guarantee.guarantee_id)).filter(
            Guarantee.loan_id == loan.loan_id
        ).scalar() or 0
        
        # Calculate remaining principal
        remaining_principal = loan.principal - total_principal_paid
        
        results.append({
            "loan_id": loan.loan_id,
            "borrower_type": loan.borrower_type,
            "borrower_id": loan.borrower_id,
            "guarantor_id": loan.guarantor_id,
            "principal": loan.principal,
            "interest_rate": loan.interest_rate,
            "status": loan.status,
            "start_date": loan.start_date,
            "end_date": loan.end_date,
            "total_principal_paid": total_principal_paid,
            "total_interest_paid": total_interest_paid,
            "remaining_principal": remaining_principal,
            "guarantor_count": guarantor_count
        })
    
    return results


@router.get("/distributions/monthly")
def get_monthly_distributions_report(
    year: int = Query(...),
    month: Optional[int] = Query(None),
    member_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """Get monthly distributions report"""
    query = db.query(InterestDistribution).filter(
        func.extract('year', InterestDistribution.distribution_date) == year
    )
    
    if month:
        query = query.filter(func.extract('month', InterestDistribution.distribution_date) == month)
    
    if member_id:
        query = query.filter(InterestDistribution.member_id == member_id)
    
    distributions = query.all()
    
    # Group by member
    member_totals = {}
    for dist in distributions:
        member_id = dist.member_id
        if member_id not in member_totals:
            member_totals[member_id] = {
                "base_distributions": Decimal('0'),
                "guarantor_bonuses": Decimal('0'),
                "total_distributions": Decimal('0'),
                "distribution_count": 0
            }
        
        if dist.is_guarantor_bonus:
            member_totals[member_id]["guarantor_bonuses"] += dist.distributed_amount
        else:
            member_totals[member_id]["base_distributions"] += dist.distributed_amount
        
        member_totals[member_id]["total_distributions"] += dist.distributed_amount
        member_totals[member_id]["distribution_count"] += 1
    
    return {
        "year": year,
        "month": month,
        "member_totals": member_totals,
        "total_distributions": len(distributions)
    }


@router.get("/cash-flow")
def get_cash_flow_report(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    transaction_type: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get cash flow report"""
    query = db.query(CashTransaction)
    
    if start_date:
        query = query.filter(func.date(CashTransaction.transaction_date) >= start_date)
    
    if end_date:
        query = query.filter(func.date(CashTransaction.transaction_date) <= end_date)
    
    if transaction_type:
        query = query.filter(CashTransaction.transaction_type == transaction_type)
    
    transactions = query.order_by(CashTransaction.transaction_date).all()
    
    # Calculate running balance
    running_balance = Decimal('0')
    results = []
    
    for trans in transactions:
        running_balance += trans.amount
        results.append({
            "trans_id": trans.trans_id,
            "transaction_type": trans.transaction_type,
            "debit_account": trans.debit_account,
            "credit_account": trans.credit_account,
            "amount": trans.amount,
            "reference_id": trans.reference_id,
            "notes": trans.notes,
            "transaction_date": trans.transaction_date,
            "running_balance": running_balance
        })
    
    return {
        "transactions": results,
        "final_balance": running_balance,
        "transaction_count": len(transactions)
    }


@router.get("/member/{member_id}/detailed")
def get_member_detailed_report(
    member_id: int,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    """Get detailed report for a specific member"""
    # Verify member exists
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Get member balance
    balance = db.query(MemberBalance).filter(MemberBalance.member_id == member_id).first()
    
    # Get funds
    funds_query = db.query(Fund).filter(Fund.member_id == member_id)
    if start_date:
        funds_query = funds_query.filter(Fund.deposit_date >= start_date)
    if end_date:
        funds_query = funds_query.filter(Fund.deposit_date <= end_date)
    funds = funds_query.all()
    
    # Get loans as guarantor
    guarantor_loans = db.query(Loan).filter(Loan.guarantor_id == member_id).all()
    
    # Get loans as borrower
    borrower_loans = db.query(Loan).filter(
        and_(Loan.borrower_type == 'member', Loan.borrower_id == member_id)
    ).all()
    
    # Get distributions
    distributions_query = db.query(InterestDistribution).filter(
        InterestDistribution.member_id == member_id
    )
    if start_date:
        distributions_query = distributions_query.filter(
            InterestDistribution.distribution_date >= start_date
        )
    if end_date:
        distributions_query = distributions_query.filter(
            InterestDistribution.distribution_date <= end_date
        )
    distributions = distributions_query.all()
    
    # Calculate totals
    total_deposits = sum(fund.amount for fund in funds if fund.withdrawal_date is None)
    total_withdrawals = sum(fund.amount for fund in funds if fund.withdrawal_date is not None)
    total_distributions = sum(dist.distributed_amount for dist in distributions)
    
    return {
        "member": {
            "member_id": member.member_id,
            "full_name": member.full_name,
            "is_active": member.is_active,
            "joined_date": member.joined_date
        },
        "balance": {
            "current_balance": balance.current_balance if balance else Decimal('0'),
            "updated_at": balance.updated_at if balance else None
        },
        "funds": {
            "total_deposits": total_deposits,
            "total_withdrawals": total_withdrawals,
            "count": len(funds)
        },
        "loans": {
            "as_guarantor": len(guarantor_loans),
            "as_borrower": len(borrower_loans)
        },
        "distributions": {
            "total_amount": total_distributions,
            "count": len(distributions)
        }
    }


@router.get("/system/health")
def get_system_health_report(db: Session = Depends(get_db)):
    """Get system health report"""
    try:
        # Test database connection
        db.execute(text("SELECT 1"))
        
        # Get basic counts
        member_count = db.query(func.count(Member.member_id)).scalar() or 0
        loan_count = db.query(func.count(Loan.loan_id)).scalar() or 0
        payment_count = db.query(func.count(LoanPayment.payment_id)).scalar() or 0
        distribution_count = db.query(func.count(InterestDistribution.dist_id)).scalar() or 0
        
        # Get recent activity
        recent_payments = db.query(func.count(LoanPayment.payment_id)).filter(
            LoanPayment.payment_date >= func.current_date() - text("INTERVAL '30 days'")
        ).scalar() or 0
        
        recent_distributions = db.query(func.count(InterestDistribution.dist_id)).filter(
            InterestDistribution.distribution_date >= func.current_date() - text("INTERVAL '30 days'")
        ).scalar() or 0
        
        return {
            "status": "healthy",
            "database_connection": "connected",
            "counts": {
                "members": member_count,
                "loans": loan_count,
                "payments": payment_count,
                "distributions": distribution_count
            },
            "recent_activity": {
                "payments_last_30_days": recent_payments,
                "distributions_last_30_days": recent_distributions
            },
            "timestamp": datetime.now()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database_connection": "failed",
            "error": str(e),
            "timestamp": datetime.now()
        }
