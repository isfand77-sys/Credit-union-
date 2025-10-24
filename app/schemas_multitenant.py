"""
Pydantic schemas for Multi-tenant Credit Union Management System
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal
from enum import Enum

# Enums
class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    ORG_ADMIN = "org_admin"
    ORG_MEMBER = "org_member"
    ORG_BORROWER = "org_borrower"

class OrganizationStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"

# Organization schemas
class OrganizationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=50)
    email: Optional[EmailStr] = None
    website: Optional[str] = None

class OrganizationCreate(OrganizationBase):
    admin_email: EmailStr
    admin_password: str = Field(..., min_length=6)
    admin_full_name: str = Field(..., min_length=1, max_length=255)

class OrganizationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=50)
    email: Optional[EmailStr] = None
    website: Optional[str] = None
    status: Optional[OrganizationStatus] = None

class Organization(OrganizationBase):
    org_id: int
    status: OrganizationStatus
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# User schemas
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)
    role: UserRole

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)
    org_id: int

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None

class User(UserBase):
    user_id: int
    status: UserStatus
    org_id: int
    last_login: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Auth schemas
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=6)
    org_id: int

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: User
    organization: Organization

# Updated Member schemas
class MemberBase(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = None
    member_number: str = Field(..., min_length=1, max_length=50)
    member_type: str = Field(default="internal", pattern="^(internal|external)$")

class MemberCreate(MemberBase):
    org_id: int
    user_id: Optional[int] = None  # For internal members with user account

class MemberUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = None
    member_number: Optional[str] = Field(None, min_length=1, max_length=50)
    is_active: Optional[bool] = None

class Member(MemberBase):
    member_id: int
    user_id: Optional[int]
    org_id: int
    joined_date: date
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Fund schemas (updated)
class FundBase(BaseModel):
    amount: Decimal = Field(..., gt=0)
    notes: Optional[str] = None

class FundCreate(FundBase):
    member_id: int
    org_id: int
    deposit_date: Optional[date] = None
    withdrawal_date: Optional[date] = None

class FundUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0)
    withdrawal_date: Optional[date] = None
    notes: Optional[str] = None

class Fund(FundBase):
    fund_id: int
    member_id: int
    org_id: int
    deposit_date: date
    withdrawal_date: Optional[date]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Member Balance schemas (updated)
class MemberBalance(BaseModel):
    member_id: int
    org_id: int
    current_balance: Decimal = Field(...)
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Loan schemas (updated)
class LoanBase(BaseModel):
    borrower_type: str = Field(..., pattern="^(member|external)$")
    borrower_id: Optional[int] = None
    guarantor_id: Optional[int] = None
    principal: Decimal = Field(..., gt=0)
    interest_rate: Decimal = Field(..., ge=0, le=100)
    start_date: date
    end_date: Optional[date] = None

class LoanCreate(LoanBase):
    org_id: int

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
    org_id: int
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

# Loan Payment schemas (updated)
class LoanPaymentBase(BaseModel):
    payment_date: date
    principal_paid: Decimal = Field(default=0, ge=0)
    interest_paid: Decimal = Field(default=0, ge=0)

class LoanPaymentCreate(LoanPaymentBase):
    loan_id: int
    org_id: int

class LoanPaymentUpdate(BaseModel):
    payment_date: Optional[date] = None
    principal_paid: Optional[Decimal] = Field(None, ge=0)
    interest_paid: Optional[Decimal] = Field(None, ge=0)

class LoanPayment(LoanPaymentBase):
    payment_id: int
    loan_id: int
    org_id: int
    total_payment: Decimal
    created_at: datetime
    
    class Config:
        from_attributes = True

# Guarantee schemas (updated)
class GuaranteeBase(BaseModel):
    risk_bonus_percent: Decimal = Field(default=10.00, ge=0, le=100)

class GuaranteeCreate(GuaranteeBase):
    loan_id: int
    guarantor_id: int
    org_id: int

class GuaranteeUpdate(BaseModel):
    risk_bonus_percent: Optional[Decimal] = Field(None, ge=0, le=100)

class Guarantee(GuaranteeBase):
    guarantee_id: int
    loan_id: int
    guarantor_id: int
    org_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Interest Distribution schemas (updated)
class InterestDistributionBase(BaseModel):
    distributed_amount: Decimal = Field(...)
    distribution_date: date
    is_guarantor_bonus: bool = False

class InterestDistributionCreate(InterestDistributionBase):
    loan_id: int
    member_id: int
    org_id: int

class InterestDistribution(InterestDistributionBase):
    dist_id: int
    loan_id: int
    member_id: int
    org_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Cash Transaction schemas (updated)
class CashTransactionBase(BaseModel):
    transaction_type: str
    debit_account: Optional[str] = None
    credit_account: Optional[str] = None
    amount: Decimal = Field(...)
    reference_id: Optional[int] = None
    notes: Optional[str] = None

class CashTransactionCreate(CashTransactionBase):
    org_id: int

class CashTransaction(CashTransactionBase):
    trans_id: int
    org_id: int
    transaction_date: datetime
    
    class Config:
        from_attributes = True

# Response schemas with relationships
class OrganizationWithStats(Organization):
    total_members: int
    active_members: int
    total_loans: int
    active_loans: int
    total_balance: Decimal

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
class OrganizationSummary(BaseModel):
    total_organizations: int
    active_organizations: int
    total_members: int
    total_loans: int
    total_balance: Decimal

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



