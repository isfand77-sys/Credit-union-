"""
Payments router for Credit Union Management System
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, text, and_
from typing import List, Optional
from decimal import Decimal
from datetime import date

from app.db import get_db
from app.models import LoanPayment, Loan, Member, MemberBalance
from app.schemas import (
    LoanPayment as LoanPaymentSchema,
    LoanPaymentCreate,
    LoanPaymentUpdate
)

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/", response_model=LoanPaymentSchema)
def create_payment(payment: LoanPaymentCreate, db: Session = Depends(get_db)):
    """Create a new loan payment"""
    # Verify loan exists
    loan = db.query(Loan).filter(Loan.loan_id == payment.loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    if loan.status != 'active':
        raise HTTPException(status_code=400, detail="Cannot make payment on inactive loan")
    
    # Validate payment amounts
    if payment.principal_paid < 0 or payment.interest_paid < 0:
        raise HTTPException(status_code=400, detail="Payment amounts cannot be negative")
    
    if payment.principal_paid == 0 and payment.interest_paid == 0:
        raise HTTPException(status_code=400, detail="At least one payment amount must be greater than 0")
    
    db_payment = LoanPayment(**payment.dict())
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    
    # Check if loan is fully paid
    total_principal_paid = db.query(func.sum(LoanPayment.principal_paid)).filter(
        LoanPayment.loan_id == payment.loan_id
    ).scalar() or Decimal('0')
    
    if total_principal_paid >= loan.principal:
        loan.status = 'paid'
        loan.end_date = payment.payment_date
        db.commit()
    
    return db_payment


@router.get("/", response_model=List[LoanPaymentSchema])
def get_payments(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    loan_id: Optional[int] = Query(None),
    member_id: Optional[int] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    """Get all payments with optional filtering"""
    query = db.query(LoanPayment)
    
    if loan_id:
        query = query.filter(LoanPayment.loan_id == loan_id)
    
    if member_id:
        # Filter by member through loan guarantor or borrower
        query = query.join(Loan).filter(
            or_(
                Loan.guarantor_id == member_id,
                and_(Loan.borrower_type == 'member', Loan.borrower_id == member_id)
            )
        )
    
    if start_date:
        query = query.filter(LoanPayment.payment_date >= start_date)
    
    if end_date:
        query = query.filter(LoanPayment.payment_date <= end_date)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{payment_id}", response_model=LoanPaymentSchema)
def get_payment(payment_id: int, db: Session = Depends(get_db)):
    """Get a specific payment"""
    payment = db.query(LoanPayment).filter(LoanPayment.payment_id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    return payment


@router.put("/{payment_id}", response_model=LoanPaymentSchema)
def update_payment(
    payment_id: int,
    payment_update: LoanPaymentUpdate,
    db: Session = Depends(get_db)
):
    """Update a payment"""
    payment = db.query(LoanPayment).filter(LoanPayment.payment_id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    update_data = payment_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(payment, field, value)
    
    db.commit()
    db.refresh(payment)
    return payment


@router.delete("/{payment_id}")
def delete_payment(payment_id: int, db: Session = Depends(get_db)):
    """Delete a payment"""
    payment = db.query(LoanPayment).filter(LoanPayment.payment_id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    db.delete(payment)
    db.commit()
    return {"message": "Payment deleted successfully"}


@router.get("/summary/totals")
def get_payment_totals(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    loan_id: Optional[int] = Query(None),
    db: Session = Depends(get_db)
):
    """Get payment totals for a period"""
    query = db.query(LoanPayment)
    
    if start_date:
        query = query.filter(LoanPayment.payment_date >= start_date)
    
    if end_date:
        query = query.filter(LoanPayment.payment_date <= end_date)
    
    if loan_id:
        query = query.filter(LoanPayment.loan_id == loan_id)
    
    total_principal = query.with_entities(func.sum(LoanPayment.principal_paid)).scalar() or Decimal('0')
    total_interest = query.with_entities(func.sum(LoanPayment.interest_paid)).scalar() or Decimal('0')
    total_payments = query.with_entities(func.count(LoanPayment.payment_id)).scalar() or 0
    
    return {
        "total_principal_paid": total_principal,
        "total_interest_paid": total_interest,
        "total_amount_paid": total_principal + total_interest,
        "total_payments_count": total_payments
    }


@router.get("/summary/by-member/{member_id}")
def get_member_payment_summary(
    member_id: int,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):
    """Get payment summary for a specific member"""
    # Verify member exists
    member = db.query(Member).filter(Member.member_id == member_id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Get payments as guarantor
    guarantor_payments = db.query(LoanPayment).join(Loan).filter(
        Loan.guarantor_id == member_id
    )
    
    # Get payments as borrower
    borrower_payments = db.query(LoanPayment).join(Loan).filter(
        and_(Loan.borrower_type == 'member', Loan.borrower_id == member_id)
    )
    
    if start_date:
        guarantor_payments = guarantor_payments.filter(LoanPayment.payment_date >= start_date)
        borrower_payments = borrower_payments.filter(LoanPayment.payment_date >= start_date)
    
    if end_date:
        guarantor_payments = guarantor_payments.filter(LoanPayment.payment_date <= end_date)
        borrower_payments = borrower_payments.filter(LoanPayment.payment_date <= end_date)
    
    # Calculate totals
    guarantor_principal = guarantor_payments.with_entities(
        func.sum(LoanPayment.principal_paid)
    ).scalar() or Decimal('0')
    
    guarantor_interest = guarantor_payments.with_entities(
        func.sum(LoanPayment.interest_paid)
    ).scalar() or Decimal('0')
    
    borrower_principal = borrower_payments.with_entities(
        func.sum(LoanPayment.principal_paid)
    ).scalar() or Decimal('0')
    
    borrower_interest = borrower_payments.with_entities(
        func.sum(LoanPayment.interest_paid)
    ).scalar() or Decimal('0')
    
    return {
        "member_id": member_id,
        "as_guarantor": {
            "principal_paid": guarantor_principal,
            "interest_paid": guarantor_interest,
            "total_paid": guarantor_principal + guarantor_interest
        },
        "as_borrower": {
            "principal_paid": borrower_principal,
            "interest_paid": borrower_interest,
            "total_paid": borrower_principal + borrower_interest
        }
    }
