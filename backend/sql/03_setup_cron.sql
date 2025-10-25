-- Credit Union Management System - pg_cron Setup
-- This file sets up the monthly interest distribution job

-- Grant necessary permissions for pg_cron
-- Note: These commands should be run as a superuser or database owner

-- Grant usage on cron schema to application user
-- Replace 'app_user' with your actual application database user
GRANT USAGE ON SCHEMA cron TO app_user;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA cron TO app_user;

-- Schedule monthly interest distribution
-- Runs on the 1st day of each month at 2:00 AM
SELECT cron.schedule(
  'monthly_interest_distribution',
  '0 2 1 * *',  -- At 02:00 on day-of-month 1
  $$ SELECT fn_distribute_interest(); $$
);

-- Optional: Schedule daily balance updates (if needed)
-- SELECT cron.schedule(
--   'daily_balance_update',
--   '0 1 * * *',  -- At 01:00 every day
--   $$ 
--   UPDATE member_balances 
--   SET updated_at = NOW() 
--   WHERE updated_at < CURRENT_DATE;
--   $$
-- );

-- View scheduled jobs
-- SELECT * FROM cron.job;

-- View job run history
-- SELECT * FROM cron.job_run_details ORDER BY start_time DESC;

-- To remove a scheduled job (if needed):
-- SELECT cron.unschedule('monthly_interest_distribution');

-- Manual trigger for testing (uncomment to test):
-- SELECT fn_distribute_interest();
