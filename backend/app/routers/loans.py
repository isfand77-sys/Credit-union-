"""
Loans router for Credit Union Management System
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from typing import List, Optional
from decimal import Decimal

from app.db import get_db
from app.models import Loan, LoanPayment, Guarantee, Member, MemberBalance
from app.schemas import (
    Loan as LoanSchema,
    LoanCreate,
    LoanUpdate,
    LoanWithDetails,
    LoanPayment as LoanPaymentSchema,
    LoanPaymentCreate,
    LoanPaymentUpdate,
    Guarantee as GuaranteeSchema,
    GuaranteeCreate,
    GuaranteeUpdate
)

router = APIRouter(prefix="/loans", tags=["loans"])


@router.post("/", response_model=LoanSchema)
def create_loan(loan: LoanCreate, db: Session = Depends(get_db)):
    """Create a new loan"""
    # Validate guarantor if provided
    if loan.guarantor_id:
        guarantor = db.query(Member).filter(Member.member_id == loan.guarantor_id).first()
        if not guarantor:
            raise HTTPException(status_code=404, detail="Guarantor not found")
        if not guarantor.is_active:
            raise HTTPException(status_code=400, detail="Guarantor is not active")
    
    # Validate borrower if it's a member
    if loan.borrower_type == "member" and loan.borrower_id:
        borrower = db.query(Member).filter(Member.member_id == loan.borrower_id).first()
        if not borrower:
            raise HTTPException(status_code=404, detail="Borrower member not found")
        if not borrower.is_active:
            raise HTTPException(status_code=400, detail="Borrower member is not active")
    
    db_loan = Loan(**loan.dict())
    db.add(db_loan)
    db.commit()
    db.refresh(db_loan)
    
    return db_loan


@router.get("/", response_model=List[LoanSchema])
def get_loans(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    borrower_type: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get all loans with optional filtering"""
    query = db.query(Loan)
    
    if status:
        query = query.filter(Loan.status == status)
    if borrower_type:
        query = query.filter(Loan.borrower_type == borrower_type)
    
    return query.offset(skip).limit(limit).all()


@router.get("/{loan_id}", response_model=LoanWithDetails)
def get_loan(loan_id: int, db: Session = Depends(get_db)):
    """Get a specific loan with details"""
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Get payments
    payments = db.query(LoanPayment).filter(LoanPayment.loan_id == loan_id).all()
    
    # Get guarantees
    guarantees = db.query(Guarantee).filter(Guarantee.loan_id == loan_id).all()
    
    # Calculate totals
    total_principal_paid = db.query(func.sum(LoanPayment.principal_paid)).filter(
        LoanPayment.loan_id == loan_id
    ).scalar() or Decimal('0')
    
    total_interest_paid = db.query(func.sum(LoanPayment.interest_paid)).filter(
        LoanPayment.loan_id == loan_id
    ).scalar() or Decimal('0')
    
    loan_dict = loan.__dict__.copy()
    loan_dict['payments'] = payments
    loan_dict['guarantees'] = guarantees
    loan_dict['total_principal_paid'] = total_principal_paid
    loan_dict['total_interest_paid'] = total_interest_paid
    
    return loan_dict


@router.put("/{loan_id}", response_model=LoanSchema)
def update_loan(loan_id: int, loan_update: LoanUpdate, db: Session = Depends(get_db)):
    """Update a loan"""
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    update_data = loan_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(loan, field, value)
    
    db.commit()
    db.refresh(loan)
    return loan


@router.delete("/{loan_id}")
def delete_loan(loan_id: int, db: Session = Depends(get_db)):
    """Delete a loan (only if no payments have been made)"""
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Check if any payments have been made
    payment_count = db.query(func.count(LoanPayment.payment_id)).filter(
        LoanPayment.loan_id == loan_id
    ).scalar()
    
    if payment_count > 0:
        raise HTTPException(
            status_code=400, 
            detail="Cannot delete loan with existing payments"
        )
    
    db.delete(loan)
    db.commit()
    return {"message": "Loan deleted successfully"}


# Loan Payment endpoints
@router.post("/{loan_id}/payments", response_model=LoanPaymentSchema)
def add_loan_payment(
    loan_id: int,
    payment: LoanPaymentCreate,
    db: Session = Depends(get_db)
):
    """Add a payment for a loan"""
    # Verify loan exists
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    payment_data = payment.dict()
    payment_data['loan_id'] = loan_id
    
    db_payment = LoanPayment(**payment_data)
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    
    return db_payment


@router.get("/{loan_id}/payments", response_model=List[LoanPaymentSchema])
def get_loan_payments(
    loan_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all payments for a loan"""
    return db.query(LoanPayment).filter(
        LoanPayment.loan_id == loan_id
    ).offset(skip).limit(limit).all()


@router.put("/{loan_id}/payments/{payment_id}", response_model=LoanPaymentSchema)
def update_loan_payment(
    loan_id: int,
    payment_id: int,
    payment_update: LoanPaymentUpdate,
    db: Session = Depends(get_db)
):
    """Update a loan payment"""
    payment = db.query(LoanPayment).filter(
        LoanPayment.payment_id == payment_id,
        LoanPayment.loan_id == loan_id
    ).first()
    
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    update_data = payment_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(payment, field, value)
    
    db.commit()
    db.refresh(payment)
    return payment


# Guarantee endpoints
@router.post("/{loan_id}/guarantees", response_model=GuaranteeSchema)
def add_guarantee(
    loan_id: int,
    guarantee: GuaranteeCreate,
    db: Session = Depends(get_db)
):
    """Add a guarantor to a loan"""
    # Verify loan exists
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Verify guarantor exists and is active
    guarantor = db.query(Member).filter(Member.member_id == guarantee.guarantor_id).first()
    if not guarantor:
        raise HTTPException(status_code=404, detail="Guarantor not found")
    if not guarantor.is_active:
        raise HTTPException(status_code=400, detail="Guarantor is not active")
    
    # Check if guarantor already exists for this loan
    existing_guarantee = db.query(Guarantee).filter(
        Guarantee.loan_id == loan_id,
        Guarantee.guarantor_id == guarantee.guarantor_id
    ).first()
    
    if existing_guarantee:
        raise HTTPException(
            status_code=400, 
            detail="Guarantor already exists for this loan"
        )
    
    guarantee_data = guarantee.dict()
    guarantee_data['loan_id'] = loan_id
    
    db_guarantee = Guarantee(**guarantee_data)
    db.add(db_guarantee)
    db.commit()
    db.refresh(db_guarantee)
    
    return db_guarantee


@router.get("/{loan_id}/guarantees", response_model=List[GuaranteeSchema])
def get_loan_guarantees(loan_id: int, db: Session = Depends(get_db)):
    """Get all guarantors for a loan"""
    return db.query(Guarantee).filter(Guarantee.loan_id == loan_id).all()


@router.put("/{loan_id}/guarantees/{guarantee_id}", response_model=GuaranteeSchema)
def update_guarantee(
    loan_id: int,
    guarantee_id: int,
    guarantee_update: GuaranteeUpdate,
    db: Session = Depends(get_db)
):
    """Update a guarantee"""
    guarantee = db.query(Guarantee).filter(
        Guarantee.guarantee_id == guarantee_id,
        Guarantee.loan_id == loan_id
    ).first()
    
    if not guarantee:
        raise HTTPException(status_code=404, detail="Guarantee not found")
    
    update_data = guarantee_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(guarantee, field, value)
    
    db.commit()
    db.refresh(guarantee)
    return guarantee


@router.delete("/{loan_id}/guarantees/{guarantee_id}")
def remove_guarantee(loan_id: int, guarantee_id: int, db: Session = Depends(get_db)):
    """Remove a guarantor from a loan"""
    guarantee = db.query(Guarantee).filter(
        Guarantee.guarantee_id == guarantee_id,
        Guarantee.loan_id == loan_id
    ).first()
    
    if not guarantee:
        raise HTTPException(status_code=404, detail="Guarantee not found")
    
    db.delete(guarantee)
    db.commit()
    return {"message": "Guarantee removed successfully"}
