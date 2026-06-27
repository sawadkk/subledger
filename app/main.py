from fastapi import FastAPI

from app.routes import customers, invoices, payments, plans, subscriptions

app = FastAPI(title="SubLedger", version="1.0.0")

app.include_router(plans.router)
app.include_router(customers.router)
app.include_router(subscriptions.router)
app.include_router(invoices.router)
app.include_router(payments.router)
