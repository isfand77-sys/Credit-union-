-- Multi-tenant Credit Union Management System - Database Schema
-- This file contains all table creation statements for multi-tenant support

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pg_cron;

-- 1. Organizations table
CREATE TABLE IF NOT EXISTS organizations (
    org_id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    address TEXT,
    phone VARCHAR(50),
    email VARCHAR(255),
    website VARCHAR(255),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'suspended')),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 2. Users table for authentication
CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('super_admin', 'org_admin', 'org_member', 'org_borrower')),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'pending')),
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    last_login TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 3. Updated Members table with organization support
CREATE TABLE IF NOT EXISTS members_new (
    member_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON DELETE CASCADE,
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(50),
    address TEXT,
    member_number VARCHAR(50) NOT NULL,
    joined_date DATE DEFAULT CURRENT_DATE,
    is_active BOOLEAN DEFAULT TRUE,
    member_type VARCHAR(20) DEFAULT 'internal' CHECK (member_type IN ('internal','external')),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(org_id, member_number)
);

-- 4. Updated Funds table
CREATE TABLE IF NOT EXISTS funds_new (
    fund_id SERIAL PRIMARY KEY,
    member_id INT REFERENCES members_new(member_id) ON DELETE CASCADE NOT NULL,
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    amount NUMERIC(12,2) NOT NULL,
    deposit_date DATE DEFAULT CURRENT_DATE,
    withdrawal_date DATE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 5. Updated Member balances
CREATE TABLE IF NOT EXISTS member_balances_new (
    member_id INT PRIMARY KEY REFERENCES members_new(member_id) ON DELETE CASCADE,
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    current_balance NUMERIC(12,2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 6. Updated Loans table
CREATE TABLE IF NOT EXISTS loans_new (
    loan_id SERIAL PRIMARY KEY,
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    borrower_type TEXT CHECK (borrower_type IN ('member','external')) NOT NULL,
    borrower_id INT, -- Can reference members or external entities
    guarantor_id INT REFERENCES members_new(member_id) ON DELETE SET NULL,
    principal NUMERIC(12,2) NOT NULL,
    interest_rate NUMERIC(5,2) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'paid', 'defaulted', 'cancelled')),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 7. Updated Loan payments
CREATE TABLE IF NOT EXISTS loan_payments_new (
    payment_id SERIAL PRIMARY KEY,
    loan_id INT REFERENCES loans_new(loan_id) ON DELETE CASCADE NOT NULL,
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    payment_date DATE NOT NULL,
    principal_paid NUMERIC(12,2) DEFAULT 0,
    interest_paid NUMERIC(12,2) DEFAULT 0,
    total_payment NUMERIC(12,2) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 8. Updated Guarantees
CREATE TABLE IF NOT EXISTS guarantees_new (
    guarantee_id SERIAL PRIMARY KEY,
    loan_id INT REFERENCES loans_new(loan_id) ON DELETE CASCADE NOT NULL,
    guarantor_id INT REFERENCES members_new(member_id) ON DELETE CASCADE NOT NULL,
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    risk_bonus_percent NUMERIC(5,2) DEFAULT 10.00,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 9. Updated Interest distribution
CREATE TABLE IF NOT EXISTS interest_distribution_new (
    dist_id SERIAL PRIMARY KEY,
    loan_id INT REFERENCES loans_new(loan_id) ON DELETE CASCADE NOT NULL,
    member_id INT REFERENCES members_new(member_id) ON DELETE CASCADE NOT NULL,
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    distributed_amount NUMERIC(12,2) NOT NULL,
    distribution_date DATE NOT NULL,
    is_guarantor_bonus BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 10. Updated Cash transactions
CREATE TABLE IF NOT EXISTS cash_transactions_new (
    trans_id SERIAL PRIMARY KEY,
    org_id INT REFERENCES organizations(org_id) ON DELETE CASCADE NOT NULL,
    transaction_type TEXT NOT NULL,
    debit_account TEXT,
    credit_account TEXT,
    amount NUMERIC(12,2) NOT NULL,
    reference_id INT,
    notes TEXT,
    transaction_date TIMESTAMP DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_users_org_id ON users(org_id);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_members_org_id ON members_new(org_id);
CREATE INDEX IF NOT EXISTS idx_members_user_id ON members_new(user_id);
CREATE INDEX IF NOT EXISTS idx_members_member_number ON members_new(org_id, member_number);
CREATE INDEX IF NOT EXISTS idx_funds_org_id ON funds_new(org_id);
CREATE INDEX IF NOT EXISTS idx_funds_member_id ON funds_new(member_id);
CREATE INDEX IF NOT EXISTS idx_loans_org_id ON loans_new(org_id);
CREATE INDEX IF NOT EXISTS idx_loans_borrower_type ON loans_new(borrower_type);
CREATE INDEX IF NOT EXISTS idx_loans_status ON loans_new(status);
CREATE INDEX IF NOT EXISTS idx_loan_payments_org_id ON loan_payments_new(org_id);
CREATE INDEX IF NOT EXISTS idx_guarantees_org_id ON guarantees_new(org_id);
CREATE INDEX IF NOT EXISTS idx_interest_distribution_org_id ON interest_distribution_new(org_id);
CREATE INDEX IF NOT EXISTS idx_cash_transactions_org_id ON cash_transactions_new(org_id);

-- Create triggers for updating timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_organizations_updated_at BEFORE UPDATE ON organizations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_members_updated_at BEFORE UPDATE ON members_new
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_loans_updated_at BEFORE UPDATE ON loans_new
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_member_balances_updated_at BEFORE UPDATE ON member_balances_new
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default super admin organization and user
INSERT INTO organizations (name, description, email, status) 
VALUES ('System Administration', 'Default system administration organization', 'admin@system.local', 'active')
ON CONFLICT DO NOTHING;

-- Note: Super admin user will be created through the API with proper password hashing



