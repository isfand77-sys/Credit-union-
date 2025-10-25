-- Credit Union Management System - Database Schema
-- This file contains all table creation statements

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pg_cron;

-- 1. Members table
CREATE TABLE IF NOT EXISTS members (
    member_id SERIAL PRIMARY KEY,
    full_name TEXT NOT NULL,
    joined_date DATE DEFAULT CURRENT_DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 2. Funds table (deposits/withdrawals)
CREATE TABLE IF NOT EXISTS funds (
    fund_id SERIAL PRIMARY KEY,
    member_id INT REFERENCES members(member_id) ON DELETE CASCADE,
    amount NUMERIC(12,2) NOT NULL,
    deposit_date DATE DEFAULT CURRENT_DATE,
    withdrawal_date DATE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 3. Member balances (current balance per member)
CREATE TABLE IF NOT EXISTS member_balances (
    member_id INT PRIMARY KEY REFERENCES members(member_id) ON DELETE CASCADE,
    current_balance NUMERIC(12,2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 4. Loans table
CREATE TABLE IF NOT EXISTS loans (
    loan_id SERIAL PRIMARY KEY,
    borrower_type TEXT CHECK (borrower_type IN ('member','external')) NOT NULL,
    borrower_id INT, -- Can reference members or external entities
    guarantor_id INT REFERENCES members(member_id) ON DELETE SET NULL,
    principal NUMERIC(12,2) NOT NULL,
    interest_rate NUMERIC(5,2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'paid', 'defaulted', 'cancelled')),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 5. Loan payments
CREATE TABLE IF NOT EXISTS loan_payments (
    payment_id SERIAL PRIMARY KEY,
    loan_id INT REFERENCES loans(loan_id) ON DELETE CASCADE,
    payment_date DATE NOT NULL,
    principal_paid NUMERIC(12,2) DEFAULT 0,
    interest_paid NUMERIC(12,2) DEFAULT 0,
    total_payment NUMERIC(12,2) GENERATED ALWAYS AS (principal_paid + interest_paid) STORED,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 6. Guarantees (guarantor relationships)
CREATE TABLE IF NOT EXISTS guarantees (
    guarantee_id SERIAL PRIMARY KEY,
    loan_id INT REFERENCES loans(loan_id) ON DELETE CASCADE,
    guarantor_id INT REFERENCES members(member_id) ON DELETE CASCADE,
    risk_bonus_percent NUMERIC(5,2) DEFAULT 10.00,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 7. Interest distribution (profit sharing)
CREATE TABLE IF NOT EXISTS interest_distribution (
    dist_id SERIAL PRIMARY KEY,
    loan_id INT REFERENCES loans(loan_id) ON DELETE CASCADE,
    member_id INT REFERENCES members(member_id) ON DELETE CASCADE,
    distributed_amount NUMERIC(12,2) NOT NULL,
    distribution_date DATE NOT NULL,
    is_guarantor_bonus BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 8. Cash transactions (journal/ledger)
CREATE TABLE IF NOT EXISTS cash_transactions (
    trans_id SERIAL PRIMARY KEY,
    transaction_type TEXT NOT NULL,
    debit_account TEXT,
    credit_account TEXT,
    amount NUMERIC(12,2) NOT NULL,
    reference_id INT,
    notes TEXT,
    transaction_date TIMESTAMP DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_funds_member_id ON funds(member_id);
CREATE INDEX IF NOT EXISTS idx_funds_deposit_date ON funds(deposit_date);
CREATE INDEX IF NOT EXISTS idx_loans_borrower_type ON loans(borrower_type);
CREATE INDEX IF NOT EXISTS idx_loans_status ON loans(status);
CREATE INDEX IF NOT EXISTS idx_loans_guarantor_id ON loans(guarantor_id);
CREATE INDEX IF NOT EXISTS idx_loan_payments_loan_id ON loan_payments(loan_id);
CREATE INDEX IF NOT EXISTS idx_loan_payments_payment_date ON loan_payments(payment_date);
CREATE INDEX IF NOT EXISTS idx_guarantees_loan_id ON guarantees(loan_id);
CREATE INDEX IF NOT EXISTS idx_guarantees_guarantor_id ON guarantees(guarantor_id);
CREATE INDEX IF NOT EXISTS idx_interest_distribution_loan_id ON interest_distribution(loan_id);
CREATE INDEX IF NOT EXISTS idx_interest_distribution_member_id ON interest_distribution(member_id);
CREATE INDEX IF NOT EXISTS idx_interest_distribution_date ON interest_distribution(distribution_date);
CREATE INDEX IF NOT EXISTS idx_cash_transactions_type ON cash_transactions(transaction_type);
CREATE INDEX IF NOT EXISTS idx_cash_transactions_date ON cash_transactions(transaction_date);

-- Create triggers for updating timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_members_updated_at BEFORE UPDATE ON members
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_loans_updated_at BEFORE UPDATE ON loans
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_member_balances_updated_at BEFORE UPDATE ON member_balances
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
