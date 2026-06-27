# SubLedger

A simplified SaaS billing backend. Manages plans, customers, subscriptions, invoices, payments, and an append-only ledger.

## Setup

### Prerequisites
- Docker and Docker Compose, or Python 3.8+ with PostgreSQL

### Option A — Full Docker

```bash
cp .env.example .env
docker-compose up --build
```

The API will be available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### Option B — Local development

```bash
# Start only the database
docker-compose up -d db

# Install dependencies
pip install -r requirements.txt

# Set environment variable
cp .env.example .env
# Edit .env with your DATABASE_URL

# Run the app
uvicorn app.main:app --reload
```

### Running tests

```bash
DATABASE_URL=sqlite:///./test.db pytest tests/ -v
```

Run a single test:

```bash
DATABASE_URL=sqlite:///./test.db pytest tests/test_payments.py::test_br7_full_payment_sets_paid -v
```

## API Reference

| Method | Path | Description |
|--------|------|-------------|
| POST | `/plans` | Create a subscription plan |
| GET | `/plans` | List all plans |
| PATCH | `/plans/{plan_id}` | Update or deactivate a plan |
| POST | `/customers` | Create a customer |
| GET | `/customers` | List all customers |
| GET | `/customers/{customer_id}` | Fetch customer details |
| GET | `/customers/{customer_id}/ledger` | Fetch customer ledger history |
| POST | `/subscriptions` | Create a subscription |
| GET | `/subscriptions` | List all subscriptions |
| PATCH | `/subscriptions/{subscription_id}/cancel` | Cancel a subscription |
| POST | `/invoices/generate` | Generate invoice for a subscription |
| GET | `/invoices/{invoice_id}` | Fetch invoice details |
| POST | `/payments/record` | Record a payment attempt |

## Assumptions and Limitations

- **No authentication**: All endpoints are publicly accessible. RBAC is out of scope.
- **No real payment gateway**: `PaymentAttempt.status` is provided by the caller (simulates a webhook from a payment provider).
- **Billing cycle days**: monthly=30, quarterly=90, yearly=365, custom=30. No proration on mid-cycle changes.
- **Currency**: Stored as a string (e.g., "USD"). No conversion logic.
- **Invoice generation**: Generates one invoice per call. Scheduling/auto-generation is out of scope.
- **Ledger is append-only**: No update or delete operations exist on `LedgerEntry`.
- **Database migrations**: Uses `Base.metadata.create_all` for simplicity. Alembic is included for production migration management.
