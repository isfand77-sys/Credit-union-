"""
Pydantic schemas for Credit Union Management System
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal


# Base schemas
class MemberBase(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=255)
    is_active: bool = True


class MemberCreate(MemberBase):
    pass


class MemberUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    is_active: Optional[bool] = None


class Member(MemberBase):
    member_id: int
    joined_date: date
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Fund schemas
class FundBase(BaseModel):
    amount: Decimal = Field(..., gt=0)
    notes: Optional[str] = None


class FundCreate(FundBase):
    member_id: int
    deposit_date: Optional[date] = None
    withdrawal_date: Optional[date] = None


class FundUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0)
    withdrawal_date: Optional[date] = None
    notes: Optional[str] = None


class Fund(FundBase):
    fund_id: int
    member_id: int
    deposit_date: date
    withdrawal_date: Optional[date]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Member Balance schemas
class MemberBalance(BaseModel):
    member_id: int
    current_balance: Decimal = Field(...)
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Loan schemas
class LoanBase(BaseModel):
    borrower_type: str = Field(..., pattern="^(member|external)$")
    borrower_id: Optional[int] = None
    guarantor_id: Optional[int] = None
    principal: Decimal = Field(..., gt=0)
    interest_rate: Decimal = Field(..., ge=0, le=100)
    start_date: date
    end_date: Optional[date] = None


class LoanCreate(LoanBase):
    pass


class LoanUpdate(BaseModel):
    borrower_type: Optional[str] = Field(None, pattern="^(member|external)$")
    borrower_id: Optional[int] = None
    guarantor_id: Optional[int] = None
    principal: Optional[Decimal] = Field(None, gt=0)
    interest_rate: Optional[Decimal] = Field(None, ge=0, le=100)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[str] = Field(None, pattern="^(active|paid|defaulted|cancelled)$")


class Loan(LoanBase):
    loan_id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Loan Payment schemas
class LoanPaymentBase(BaseModel):
    payment_date: date
    principal_paid: Decimal = Field(default=0, ge=0)
    interest_paid: Decimal = Field(default=0, ge=0)


class LoanPaymentCreate(LoanPaymentBase):
    loan_id: int


class LoanPaymentUpdate(BaseModel):
    payment_date: Optional[date] = None
    principal_paid: Optional[Decimal] = Field(None, ge=0)
    interest_paid: Optional[Decimal] = Field(None, ge=0)


class LoanPayment(LoanPaymentBase):
    payment_id: int
    loan_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Guarantee schemas
class GuaranteeBase(BaseModel):
    risk_bonus_percent: Decimal = Field(default=10.00, ge=0, le=100)


class GuaranteeCreate(GuaranteeBase):
    loan_id: int
    guarantor_id: int


class GuaranteeUpdate(BaseModel):
    risk_bonus_percent: Optional[Decimal] = Field(None, ge=0, le=100)


class Guarantee(GuaranteeBase):
    guarantee_id: int
    loan_id: int
    guarantor_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Interest Distribution schemas
class InterestDistributionBase(BaseModel):
    distributed_amount: Decimal = Field(...)
    distribution_date: date
    is_guarantor_bonus: bool = False


class InterestDistributionCreate(InterestDistributionBase):
    loan_id: int
    member_id: int


class InterestDistribution(InterestDistributionBase):
    dist_id: int
    loan_id: int
    member_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Cash Transaction schemas
class CashTransactionBase(BaseModel):
    transaction_type: str
    debit_account: Optional[str] = None
    credit_account: Optional[str] = None
    amount: Decimal = Field(...)
    reference_id: Optional[int] = None
    notes: Optional[str] = None


class CashTransactionCreate(CashTransactionBase):
    pass


class CashTransaction(CashTransactionBase):
    trans_id: int
    transaction_date: datetime
    
    class Config:
        from_attributes = True


# Response schemas with relationships
class MemberWithBalance(Member):
    member_balance: Optional[MemberBalance] = None
    total_distributions: Optional[Decimal] = None


class LoanWithDetails(Loan):
    payments: List[LoanPayment] = []
    guarantees: List[Guarantee] = []
    total_principal_paid: Optional[Decimal] = None
    total_interest_paid: Optional[Decimal] = None


class MemberWithFunds(Member):
    funds: List[Fund] = []
    member_balance: Optional[MemberBalance] = None


# Summary/Report schemas
class CreditUnionSummary(BaseModel):
    total_members: int
    active_members: int
    total_balance: Decimal
    total_loans: int
    active_loans: int
    total_loan_amount: Decimal
    total_interest_distributed: Decimal


class MemberSummary(BaseModel):
    member: Member
    current_balance: Decimal
    total_deposits: Decimal
    total_withdrawals: Decimal
    total_distributions: Decimal
    loans_as_guarantor: int
    active_guarantees: int
