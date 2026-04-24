import os
import requests
from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from models.customer import Customer

FLASK_BASE_URL = os.getenv("FLASK_BASE_URL", "http://mock-server:5000")


def fetch_all_customers_from_flask():
    """Fetch all customers from Flask mock server handling pagination."""
    all_customers = []
    page = 1
    limit = 10

    while True:
        url = f"{FLASK_BASE_URL}/api/customers"
        response = requests.get(url, params={"page": page, "limit": limit}, timeout=10)
        response.raise_for_status()
        payload = response.json()

        data = payload.get("data", [])
        all_customers.extend(data)

        total = payload.get("total", 0)
        if len(all_customers) >= total or len(data) == 0:
            break

        page += 1

    return all_customers


def parse_customer(record: dict) -> dict:
    """Parse and clean a raw customer dict."""
    dob = record.get("date_of_birth")
    created_at = record.get("created_at")

    return {
        "customer_id": record["customer_id"],
        "first_name": record["first_name"],
        "last_name": record["last_name"],
        "email": record["email"],
        "phone": record.get("phone"),
        "address": record.get("address"),
        "date_of_birth": datetime.strptime(dob, "%Y-%m-%d").date() if dob else None,
        "account_balance": Decimal(str(record["account_balance"])) if record.get("account_balance") is not None else None,
        "created_at": datetime.fromisoformat(created_at.replace("Z", "+00:00")) if created_at else None,
    }


def upsert_customers(db: Session, customers: list) -> int:
    """Upsert customer records into PostgreSQL."""
    if not customers:
        return 0

    records = [parse_customer(c) for c in customers]

    stmt = insert(Customer).values(records)
    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_={
            "first_name": stmt.excluded.first_name,
            "last_name": stmt.excluded.last_name,
            "email": stmt.excluded.email,
            "phone": stmt.excluded.phone,
            "address": stmt.excluded.address,
            "date_of_birth": stmt.excluded.date_of_birth,
            "account_balance": stmt.excluded.account_balance,
            "created_at": stmt.excluded.created_at,
        },
    )
    db.execute(stmt)
    db.commit()
    return len(records)
