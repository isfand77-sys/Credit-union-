"""
SQLAlchemy models for Credit Union Management System
"""
from sqlalchemy import Column, Integer, String, Numeric, Date, Boolean, DateTime, Text, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from app.db import Base


class Member(Base):
    __tablename__ = "members"
    
    member_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"), nullable=True)  # Optional for external members
    org_id = Column(Integer, ForeignKey("organizations.org_id", ondelete="CASCADE"), nullable=False)
    full_name = Column(String, nullable=False)
    email = Column(String(255))
    phone = Column(String(50))
    address = Column(Text)
    member_number = Column(String(50), nullable=False)  # Unique within organization
    joined_date = Column(Date, default=func.current_date())
    is_active = Column(Boolean, default=True)
    member_type = Column(String(20), default="internal")  # internal, external
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Constraints
    __table_args__ = (
        CheckConstraint("member_type IN ('internal','external')", name="check_member_type"),
    )
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    organization = relationship("Organization", foreign_keys=[org_id])
    funds = relationship("Fund", back_populates="member")
    member_balance = relationship("MemberBalance", back_populates="member", uselist=False)
    loans_as_guarantor = relationship("Loan", foreign_keys="Loan.guarantor_id", back_populates="guarantor")
    guarantees = relationship("Guarantee", back_populates="guarantor")
    interest_distributions = relationship("InterestDistribution", back_populates="member")


class Fund(Base):
    __tablename__ = "funds"
    
    fund_id = Column(Integer, primary_key=True, index=True)
    member_id = Column(Integer, ForeignKey("members.member_id", ondelete="CASCADE"), nullable=False)
    org_id = Column(Integer, ForeignKey("organizations.org_id", ondelete="CASCADE"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    deposit_date = Column(Date, default=func.current_date())
    withdrawal_date = Column(Date, nullable=True)
    notes = Column(Text)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    member = relationship("Member", back_populates="funds")
    organization = relationship("Organization", foreign_keys=[org_id])


class MemberBalance(Base):
    __tablename__ = "member_balances"
    
    member_id = Column(Integer, ForeignKey("members.member_id", ondelete="CASCADE"), primary_key=True)
    org_id = Column(Integer, ForeignKey("organizations.org_id", ondelete="CASCADE"), nullable=False)
    current_balance = Column(Numeric(12, 2), default=0)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    member = relationship("Member", back_populates="member_balance")
    organization = relationship("Organization", foreign_keys=[org_id])


class Loan(Base):
    __tablename__ = "loans"
    
    loan_id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, ForeignKey("organizations.org_id", ondelete="CASCADE"), nullable=False)
    borrower_type = Column(String, nullable=False)
    borrower_id = Column(Integer, nullable=True)  # Can reference members or external entities
    guarantor_id = Column(Integer, ForeignKey("members.member_id", ondelete="SET NULL"), nullable=True)
    principal = Column(Numeric(12, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    status = Column(String, default="active")
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Constraints
    __table_args__ = (
        CheckConstraint("borrower_type IN ('member','external')", name="check_borrower_type"),
        CheckConstraint("status IN ('active', 'paid', 'defaulted', 'cancelled')", name="check_status"),
    )
    
    # Relationships
    organization = relationship("Organization", foreign_keys=[org_id])
    guarantor = relationship("Member", foreign_keys=[guarantor_id], back_populates="loans_as_guarantor")
    payments = relationship("LoanPayment", back_populates="loan")
    guarantees = relationship("Guarantee", back_populates="loan")
    interest_distributions = relationship("InterestDistribution", back_populates="loan")


class LoanPayment(Base):
    __tablename__ = "loan_payments"
    
    payment_id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.loan_id", ondelete="CASCADE"), nullable=False)
    org_id = Column(Integer, ForeignKey("organizations.org_id", ondelete="CASCADE"), nullable=False)
    payment_date = Column(Date, nullable=False)
    principal_paid = Column(Numeric(12, 2), default=0)
    interest_paid = Column(Numeric(12, 2), default=0)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    loan = relationship("Loan", back_populates="payments")
    organization = relationship("Organization", foreign_keys=[org_id])


class Guarantee(Base):
    __tablename__ = "guarantees"
    
    guarantee_id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.loan_id", ondelete="CASCADE"), nullable=False)
    guarantor_id = Column(Integer, ForeignKey("members.member_id", ondelete="CASCADE"), nullable=False)
    org_id = Column(Integer, ForeignKey("organizations.org_id", ondelete="CASCADE"), nullable=False)
    risk_bonus_percent = Column(Numeric(5, 2), default=10.00)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    loan = relationship("Loan", back_populates="guarantees")
    guarantor = relationship("Member", back_populates="guarantees")
    organization = relationship("Organization", foreign_keys=[org_id])


class InterestDistribution(Base):
    __tablename__ = "interest_distribution"
    
    dist_id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("loans.loan_id", ondelete="CASCADE"), nullable=False)
    member_id = Column(Integer, ForeignKey("members.member_id", ondelete="CASCADE"), nullable=False)
    org_id = Column(Integer, ForeignKey("organizations.org_id", ondelete="CASCADE"), nullable=False)
    distributed_amount = Column(Numeric(12, 2), nullable=False)
    distribution_date = Column(Date, nullable=False)
    is_guarantor_bonus = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    loan = relationship("Loan", back_populates="interest_distributions")
    member = relationship("Member", back_populates="interest_distributions")
    organization = relationship("Organization", foreign_keys=[org_id])


class CashTransaction(Base):
    __tablename__ = "cash_transactions"
    
    trans_id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, ForeignKey("organizations.org_id", ondelete="CASCADE"), nullable=False)
    transaction_type = Column(String, nullable=False)
    debit_account = Column(String, nullable=True)
    credit_account = Column(String, nullable=True)
    amount = Column(Numeric(12, 2), nullable=False)
    reference_id = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    transaction_date = Column(DateTime, default=func.now())
    
    # Relationships
    organization = relationship("Organization", foreign_keys=[org_id])
