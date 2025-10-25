# Credit Union Management System

A comprehensive backend system for managing a community-based Credit Union. Members pool funds, issue loans to members and external clients, and share interest profits proportionally. External borrowers must have a member guarantor whose share covers their loan.

## 🏗️ Architecture

- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL with Supabase compatibility
- **Scheduling**: pg_cron for automated interest distribution
- **Containerization**: Docker & Docker Compose
- **API Documentation**: Swagger UI / ReDoc

## 🚀 Features

### Core Functionality
- **Member Management**: CRUD operations for credit union members
- **Fund Management**: Track deposits, withdrawals, and member balances
- **Loan Management**: Issue loans to members and external clients
- **Payment Processing**: Record loan payments (principal + interest)
- **Interest Distribution**: Automated monthly profit sharing among members
- **Guarantor System**: Risk management with guarantor bonuses
- **Cash Ledger**: Complete transaction journal
- **Reporting**: Comprehensive financial reports and analytics

### Automated Features
- **Monthly Interest Distribution**: Automated via pg_cron
- **Balance Updates**: Automatic member balance calculations
- **Loan Status Updates**: Automatic loan completion detection

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL 15+ (or Supabase)
- Docker & Docker Compose (optional)
- Git

## 🛠️ Installation & Setup

### Option 1: Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd credit_union_backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

5. **Set up database**
   - Create a PostgreSQL database
   - Run the SQL migration files in order:
     ```bash
   psql -d your_database -f sql/01_create_tables.sql
   psql -d your_database -f sql/02_create_functions.sql
   psql -d your_database -f sql/03_setup_cron.sql
   ```

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

### Option 2: Docker Compose (Recommended)

1. **Clone and navigate to the project**
   ```bash
   git clone <repository-url>
   cd credit_union_backend
   ```

2. **Start the services**
   ```bash
   docker-compose up -d
   ```

3. **Initialize the database** (first time only)
   ```bash
   docker-compose exec api python -c "from app.db import init_db; init_db()"
   ```

4. **Access the application**
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - pgAdmin: http://localhost:5050 (optional)

### Option 3: Supabase Setup

1. **Create a Supabase project**
   - Go to [supabase.com](https://supabase.com)
   - Create a new project
   - Note your database URL and API key

2. **Configure environment variables**
   ```bash
   DATABASE_URL=postgresql://postgres:[password]@[host]:5432/postgres
   SUPABASE_URL=https://[project-id].supabase.co
   SUPABASE_KEY=[your-anon-key]
   ```

3. **Run SQL migrations in Supabase SQL Editor**
   - Copy and paste the contents of `sql/01_create_tables.sql`
   - Copy and paste the contents of `sql/02_create_functions.sql`
   - Copy and paste the contents of `sql/03_setup_cron.sql`

4. **Start the application**
   ```bash
   uvicorn app.main:app --reload
   ```

## 📊 Database Schema

### Core Tables
- **members**: Credit union members
- **funds**: Member deposits and withdrawals
- **member_balances**: Current balance per member
- **loans**: Loan records (member/external borrowers)
- **loan_payments**: Payment records
- **guarantees**: Guarantor relationships
- **interest_distribution**: Profit sharing records
- **cash_transactions**: Complete transaction ledger

### Key Functions
- `fn_distribute_interest()`: Automated monthly interest distribution
- `fn_update_member_balance()`: Automatic balance updates
- `fn_get_loan_total_interest()`: Calculate loan interest totals
- `fn_get_member_total_distributions()`: Calculate member distributions

## 🔧 API Endpoints

### Base URL: `http://localhost:8000/api/v1`

#### Members
- `GET /members` - List all members
- `POST /members` - Create new member
- `GET /members/{id}` - Get member details
- `PUT /members/{id}` - Update member
- `DELETE /members/{id}` - Deactivate member
- `GET /members/{id}/summary` - Member summary report
- `POST /members/{id}/funds` - Add fund deposit
- `GET /members/{id}/funds` - Get member funds
- `GET /members/{id}/balance` - Get member balance

#### Loans
- `GET /loans` - List all loans
- `POST /loans` - Create new loan
- `GET /loans/{id}` - Get loan details
- `PUT /loans/{id}` - Update loan
- `DELETE /loans/{id}` - Delete loan
- `POST /loans/{id}/payments` - Add loan payment
- `GET /loans/{id}/payments` - Get loan payments
- `POST /loans/{id}/guarantees` - Add guarantor
- `GET /loans/{id}/guarantees` - Get loan guarantors

#### Payments
- `GET /payments` - List all payments
- `POST /payments` - Create payment
- `GET /payments/{id}` - Get payment details
- `PUT /payments/{id}` - Update payment
- `DELETE /payments/{id}` - Delete payment
- `GET /payments/summary/totals` - Payment totals
- `GET /payments/summary/by-member/{id}` - Member payment summary

#### Distributions
- `GET /distributions` - List distributions
- `POST /distributions` - Create distribution
- `GET /distributions/{id}` - Get distribution details
- `GET /distributions/summary/totals` - Distribution totals
- `GET /distributions/summary/by-member/{id}` - Member distribution summary
- `POST /distributions/trigger-monthly` - Manual distribution trigger

#### Reports
- `GET /reports/credit-union/summary` - Credit union overview
- `GET /reports/members/balances` - Member balances report
- `GET /reports/loans/performance` - Loans performance report
- `GET /reports/distributions/monthly` - Monthly distributions
- `GET /reports/cash-flow` - Cash flow report
- `GET /reports/member/{id}/detailed` - Detailed member report
- `GET /reports/system/health` - System health check

### Utility Endpoints
- `GET /` - API information
- `GET /health` - Health check
- `GET /database/test` - Database connection test
- `POST /database/init` - Initialize database
- `POST /cron/test` - Test interest distribution

## 🔄 Automated Processes

### Monthly Interest Distribution
The system automatically distributes interest profits among members on the 1st of each month at 2:00 AM:

1. **Calculates total interest** from loan payments in the current month
2. **Distributes base amount** proportionally based on member balances
3. **Adds guarantor bonuses** for risk-taking members
4. **Records all transactions** in the cash ledger

### Balance Updates
Member balances are automatically updated when:
- New deposits are made
- Withdrawals are processed
- Interest distributions are calculated

## 📈 Usage Examples

### 1. Create a Member
```bash
curl -X POST "http://localhost:8000/api/v1/members" \
  -H "Content-Type: application/json" \
  -d '{"full_name": "John Doe", "is_active": true}'
```

### 2. Add a Deposit
```bash
curl -X POST "http://localhost:8000/api/v1/members/1/funds" \
  -H "Content-Type: application/json" \
  -d '{"amount": 1000.00, "notes": "Initial deposit"}'
```

### 3. Create a Loan
```bash
curl -X POST "http://localhost:8000/api/v1/loans" \
  -H "Content-Type: application/json" \
  -d '{
    "borrower_type": "member",
    "borrower_id": 2,
    "guarantor_id": 1,
    "principal": 5000.00,
    "interest_rate": 12.5,
    "start_date": "2024-01-01"
  }'
```

### 4. Record a Payment
```bash
curl -X POST "http://localhost:8000/api/v1/loans/1/payments" \
  -H "Content-Type: application/json" \
  -d '{
    "payment_date": "2024-01-15",
    "principal_paid": 500.00,
    "interest_paid": 52.08
  }'
```

### 5. Trigger Interest Distribution
```bash
curl -X POST "http://localhost:8000/api/v1/distributions/trigger-monthly"
```

## 🐳 Docker Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down

# Rebuild and restart
docker-compose up --build -d

# Access database
docker-compose exec postgres psql -U credit_union_user -d credit_union

# Run database migrations
docker-compose exec api python -c "from app.db import execute_sql_file; execute_sql_file('sql/01_create_tables.sql')"
```

## 🔧 Configuration

### Environment Variables
```bash
DATABASE_URL=postgresql://user:password@host:port/database
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-key
SECRET_KEY=your-secret-key
```

### Database Settings
- **Connection Pool**: StaticPool for reliability
- **Auto-commit**: Disabled for transaction safety
- **Echo**: Set to False (enable for SQL debugging)

## 📊 Monitoring & Health Checks

### Health Endpoints
- `GET /health` - Overall system health
- `GET /database/test` - Database connectivity
- `GET /reports/system/health` - Detailed system status

### Logging
- Application logs via uvicorn
- Database query logging (set `echo=True` in db.py)
- Health check logs

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check DATABASE_URL format
   - Verify PostgreSQL is running
   - Check network connectivity

2. **Migration Errors**
   - Ensure PostgreSQL extensions are available
   - Check user permissions
   - Verify SQL syntax

3. **Cron Job Issues**
   - Check pg_cron extension is installed
   - Verify cron job permissions
   - Check job execution logs

4. **Docker Issues**
   - Check container logs: `docker-compose logs`
   - Verify port availability
   - Check volume mounts

### Debug Mode
```bash
# Enable SQL query logging
# Edit app/db.py: echo=True

# Run with debug logging
uvicorn app.main:app --reload --log-level debug
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation at `/docs`
3. Check system health at `/health`
4. Create an issue in the repository

---

**Built with ❤️ for community credit unions**
