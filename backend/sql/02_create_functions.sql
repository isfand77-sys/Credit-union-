-- Credit Union Management System - SQL Functions
-- This file contains the interest distribution function and other utility functions

-- Function to distribute interest among members
CREATE OR REPLACE FUNCTION fn_distribute_interest()
RETURNS VOID AS $$
DECLARE
  rec_loans RECORD;
  total_interest NUMERIC(12,2);
  rec_member RECORD;
  sum_balances NUMERIC(12,2);
  guarantor_bonus_pct NUMERIC(5,2);
  amount_for_guarantor_bonus NUMERIC(12,2);
  amount_base NUMERIC(12,2);
BEGIN
  -- Loop through all active loans that had payments this month
  FOR rec_loans IN
    SELECT l.loan_id, SUM(lp.interest_paid) AS total_int
    FROM loans l
    JOIN loan_payments lp ON lp.loan_id = l.loan_id
    WHERE l.status = 'active'
      AND date_trunc('month', lp.payment_date) = date_trunc('month', CURRENT_DATE)
    GROUP BY l.loan_id
  LOOP
    total_interest := rec_loans.total_int;
    
    -- Skip if no interest was paid
    IF total_interest IS NULL OR total_interest = 0 THEN 
      CONTINUE; 
    END IF;

    -- Get total balances of all members
    SELECT SUM(current_balance) INTO sum_balances 
    FROM member_balances 
    WHERE current_balance > 0;
    
    -- Skip if no member balances
    IF sum_balances IS NULL OR sum_balances = 0 THEN 
      CONTINUE; 
    END IF;

    -- Get guarantor bonus percentage for this loan
    SELECT risk_bonus_percent INTO guarantor_bonus_pct 
    FROM guarantees 
    WHERE loan_id = rec_loans.loan_id 
    LIMIT 1;
    
    IF guarantor_bonus_pct IS NULL THEN 
      guarantor_bonus_pct := 0; 
    END IF;

    -- Calculate amounts for distribution
    amount_for_guarantor_bonus := total_interest * guarantor_bonus_pct / 100.0;
    amount_base := total_interest - amount_for_guarantor_bonus;

    -- Distribute base amount proportionally among all members
    FOR rec_member IN 
      SELECT member_id, current_balance 
      FROM member_balances 
      WHERE current_balance > 0
    LOOP
      INSERT INTO interest_distribution (
        loan_id, 
        member_id, 
        distributed_amount, 
        distribution_date, 
        is_guarantor_bonus
      )
      VALUES (
        rec_loans.loan_id, 
        rec_member.member_id,
        ROUND((rec_member.current_balance / sum_balances) * amount_base, 2),
        CURRENT_DATE, 
        FALSE
      );
    END LOOP;

    -- Add guarantor bonus if applicable
    IF amount_for_guarantor_bonus > 0 THEN
      INSERT INTO interest_distribution (
        loan_id, 
        member_id, 
        distributed_amount, 
        distribution_date, 
        is_guarantor_bonus
      )
      SELECT 
        rec_loans.loan_id, 
        g.guarantor_id, 
        ROUND(amount_for_guarantor_bonus, 2), 
        CURRENT_DATE, 
        TRUE
      FROM guarantees g 
      WHERE g.loan_id = rec_loans.loan_id 
      LIMIT 1;
    END IF;

    -- Record cash transaction
    INSERT INTO cash_transactions (
      transaction_type, 
      debit_account, 
      credit_account, 
      amount, 
      reference_id, 
      notes
    )
    VALUES (
      'interest_income',
      'cash_fund',
      'members_accounts',
      total_interest,
      rec_loans.loan_id,
      'Начисление процентного дохода от кредита ' || rec_loans.loan_id
    );
  END LOOP;
END;
$$ LANGUAGE plpgsql;

-- Function to update member balance when funds are added/withdrawn
CREATE OR REPLACE FUNCTION fn_update_member_balance()
RETURNS TRIGGER AS $$
BEGIN
  -- Update member balance when a fund record is created or updated
  IF TG_OP = 'INSERT' THEN
    -- Add to balance
    INSERT INTO member_balances (member_id, current_balance)
    VALUES (NEW.member_id, NEW.amount)
    ON CONFLICT (member_id) 
    DO UPDATE SET 
      current_balance = member_balances.current_balance + NEW.amount,
      updated_at = NOW();
      
  ELSIF TG_OP = 'UPDATE' THEN
    -- Adjust balance based on amount change
    UPDATE member_balances 
    SET 
      current_balance = current_balance - OLD.amount + NEW.amount,
      updated_at = NOW()
    WHERE member_id = NEW.member_id;
    
  ELSIF TG_OP = 'DELETE' THEN
    -- Subtract from balance
    UPDATE member_balances 
    SET 
      current_balance = current_balance - OLD.amount,
      updated_at = NOW()
    WHERE member_id = OLD.member_id;
  END IF;
  
  RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

-- Create trigger for automatic balance updates
CREATE TRIGGER trigger_update_member_balance
  AFTER INSERT OR UPDATE OR DELETE ON funds
  FOR EACH ROW EXECUTE FUNCTION fn_update_member_balance();

-- Function to calculate total interest paid for a loan
CREATE OR REPLACE FUNCTION fn_get_loan_total_interest(loan_id_param INT)
RETURNS NUMERIC(12,2) AS $$
DECLARE
  total_interest NUMERIC(12,2);
BEGIN
  SELECT COALESCE(SUM(interest_paid), 0) INTO total_interest
  FROM loan_payments
  WHERE loan_id = loan_id_param;
  
  RETURN total_interest;
END;
$$ LANGUAGE plpgsql;

-- Function to calculate total principal paid for a loan
CREATE OR REPLACE FUNCTION fn_get_loan_total_principal(loan_id_param INT)
RETURNS NUMERIC(12,2) AS $$
DECLARE
  total_principal NUMERIC(12,2);
BEGIN
  SELECT COALESCE(SUM(principal_paid), 0) INTO total_principal
  FROM loan_payments
  WHERE loan_id = loan_id_param;
  
  RETURN total_principal;
END;
$$ LANGUAGE plpgsql;

-- Function to get member's total distributed interest
CREATE OR REPLACE FUNCTION fn_get_member_total_distributions(member_id_param INT)
RETURNS NUMERIC(12,2) AS $$
DECLARE
  total_distributions NUMERIC(12,2);
BEGIN
  SELECT COALESCE(SUM(distributed_amount), 0) INTO total_distributions
  FROM interest_distribution
  WHERE member_id = member_id_param;
  
  RETURN total_distributions;
END;
$$ LANGUAGE plpgsql;
