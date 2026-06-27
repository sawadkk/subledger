# SubLedger — Low-Level Design

## Entity Relationship Diagram

```mermaid
erDiagram
    Plan {
        int id PK
        string name
        string description
        enum billing_cycle
        numeric price
        string currency
        enum status
        datetime created_at
        datetime updated_at
    }

    Customer {
        int id PK
        string name
        string email
        string company_name
        enum status
        datetime created_at
    }

    Subscription {
        int id PK
        int customer_id FK
        int plan_id FK
        enum status
        date start_date
        date current_period_start
        date current_period_end
        datetime cancelled_at
        datetime created_at
    }

    Invoice {
        int id PK
        int subscription_id FK
        int customer_id FK
        numeric amount_due
        numeric amount_paid
        string currency
        enum status
        date period_start
        date period_end
        date due_date
        datetime created_at
    }

    PaymentAttempt {
        int id PK
        int invoice_id FK
        numeric amount
        string currency
        enum status
        string provider_reference
        string failure_reason
        datetime created_at
    }

    LedgerEntry {
        int id PK
        int customer_id FK
        int invoice_id FK
        enum entry_type
        numeric amount
        string currency
        string reference_id
        string description
        datetime created_at
    }

    Customer ||--o{ Subscription : has
    Customer ||--o{ Invoice : receives
    Customer ||--o{ LedgerEntry : has
    Plan ||--o{ Subscription : defines
    Subscription ||--o{ Invoice : generates
    Invoice ||--o{ PaymentAttempt : receives
    Invoice ||--o{ LedgerEntry : triggers
```

---

## Service Responsibility Table

| Service | Owns | Must NOT do |
|---|---|---|
| `PlanService` | Validate price > 0, validate billing cycle, handle status transitions (active → inactive) | Query customers or subscriptions |
| `CustomerService` | Enforce email uniqueness, create and list customers | Know anything about billing or payments |
| `SubscriptionService` | Create/cancel subscriptions, enforce active-plan rule, enforce no-duplicate-active rule | Calculate invoice amounts, write ledger entries |
| `InvoiceService` | Generate invoices, read plan price at generation time, ensure subscription is active | Process payments, directly update payment records |
| `PaymentService` | Record payment attempts (success/failed), enforce payment amount rules, trigger invoice status updates, call LedgerService | Write to Invoice directly except via InvoiceRepository |
| `LedgerService` | Create append-only ledger entries for all billable events, expose customer ledger history | Modify or delete any ledger entry |

---

## Repository Responsibility Table

| Repository | Entities read/written | Key methods |
|---|---|---|
| `PlanRepository` | `Plan` | `create`, `get_by_id`, `list_all`, `update` |
| `CustomerRepository` | `Customer` | `create`, `get_by_id`, `get_by_email`, `list_all` |
| `SubscriptionRepository` | `Subscription` | `create`, `get_by_id`, `get_active_by_customer_and_plan`, `list_all`, `list_by_customer`, `cancel` |
| `InvoiceRepository` | `Invoice` | `create`, `get_by_id`, `apply_payment` (updates amount_paid + status) |
| `PaymentAttemptRepository` | `PaymentAttempt` | `create` |
| `LedgerRepository` | `LedgerEntry` | `append` (insert only — no update/delete), `list_by_customer` |

---

## Business Rule Ownership Table

| # | Rule | Enforced by |
|---|---|---|
| BR-1 | Plan price must be greater than 0 | `PlanCreate` schema (`Field(gt=0)`) |
| BR-2 | Customer email must be unique | `CustomerService.create_customer` + `unique=True` DB constraint on `Customer.email` |
| BR-3 | Cannot subscribe to an inactive plan | `SubscriptionService.create_subscription` checks `plan.status == inactive` |
| BR-4 | No duplicate active subscriptions to the same plan | `SubscriptionService.create_subscription` + `SubscriptionRepository.get_active_by_customer_and_plan` |
| BR-5 | Invoice `amount_due` comes from plan price at generation time | `InvoiceService.generate_invoice` reads `subscription.plan.price` |
| BR-6 | Successful payment cannot exceed remaining unpaid amount | `PaymentService.record_payment` validates `amount <= amount_due - amount_paid` |
| BR-7 | Full payment → `paid`; partial payment → `partially_paid` | `InvoiceRepository.apply_payment` sets status based on comparison of `amount_paid` to `amount_due` |
| BR-8 | Failed payment does not increase `amount_paid` | `PaymentService.record_payment` skips `apply_payment` when status is `failed` |
| BR-9 | Ledger entries are append-only and traceable via `reference_id` | `LedgerRepository.append` is the only write method; `reference_id` encodes entity type + ID |

---

## Design Pattern: Repository Pattern

**What it is**: All database read/write operations are encapsulated in dedicated Repository classes. No SQL or ORM queries appear in services or routes.

**Why it was chosen**:
- **Testability**: Services can be tested with mock repositories without a real database.
- **Single source of truth**: If the query for "find active subscription by customer and plan" needs to change, there is exactly one place to change it.
- **Separation of concerns**: Services express business intent (`cancel_subscription`) without knowing how the ORM persists the change. Repositories express persistence intent without knowing business rules.
- **Replaceability**: Swapping PostgreSQL for another database only requires rewriting repository implementations — services and routes are untouched.

---

## Invoice Generation Flow

```
POST /invoices/generate  { subscription_id, due_date }
  │
  ▼
InvoiceService.generate_invoice()
  1. Fetch Subscription by subscription_id
     └─ 404 if not found
  2. Validate subscription.status == active
     └─ 400 if not active
  3. Read plan = subscription.plan
  4. Set amount_due = plan.price  (BR-5: snapshot price at generation time)
  5. Set currency = plan.currency
  6. Set period_start = subscription.current_period_start
  7. Set period_end   = subscription.current_period_end
  8. InvoiceRepository.create(subscription_id, customer_id, amount_due, currency,
                              period_start, period_end, due_date)
     └─ status defaults to "issued"
  9. LedgerService.record_invoice_created(customer_id, invoice.id, amount, currency)
     └─ LedgerRepository.append(entry_type="invoice_created", reference_id="invoice:{id}")
 10. Return Invoice
```

---

## Payment Recording Flow

```
POST /payments/record  { invoice_id, amount, currency, status, provider_reference, failure_reason? }
  │
  ▼
PaymentService.record_payment()
  1. Fetch Invoice by invoice_id
     └─ 404 if not found
  2. Reject if invoice.status == void  (400)
  3. If status == "success":
       a. Validate amount <= (invoice.amount_due - invoice.amount_paid)  (BR-6)
          └─ 400 if exceeded
  4. PaymentAttemptRepository.create(invoice_id, amount, currency, status,
                                     provider_reference, failure_reason)
  5. If status == "success":
       a. InvoiceRepository.apply_payment(invoice, amount)
          └─ amount_paid += amount
          └─ if amount_paid >= amount_due → status = "paid"   (BR-7)
          └─ else                         → status = "partially_paid"  (BR-7)
       b. LedgerService.record_payment_success(...)            (BR-9)
  6. If status == "failed":
       a. Invoice amount_paid unchanged                        (BR-8)
       b. LedgerService.record_payment_failure(...)            (BR-9)
  7. Return PaymentAttempt
```
