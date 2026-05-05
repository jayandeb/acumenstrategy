import os
import requests
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from models.customer import Customer

FLASK_BASE_URL = os.getenv("FLASK_BASE_URL", "http://mock-server:5001")


def fetch_all_customers() -> list[dict]:
    """Fetch all customers from Flask mock server, handling pagination."""
    all_customers = []
    page = 1
    limit = 50

    while True:
        resp = requests.get(
            f"{FLASK_BASE_URL}/api/customers",
            params={"page": page, "limit": limit},
            timeout=10,
        )
        resp.raise_for_status()
        payload = resp.json()

        data = payload.get("data", [])
        all_customers.extend(data)

        total = payload.get("total", 0)
        if len(all_customers) >= total or not data:
            break

        page += 1

    return all_customers


def parse_customer(raw: dict) -> dict:
    """Convert raw dict fields to proper Python types."""
    dob = raw.get("date_of_birth")
    if dob and isinstance(dob, str):
        dob = date.fromisoformat(dob)

    created = raw.get("created_at")
    if created and isinstance(created, str):
        created = datetime.fromisoformat(created.replace("Z", "+00:00"))

    balance = raw.get("account_balance")
    if balance is not None:
        balance = Decimal(str(balance))

    return {
        "customer_id": raw["customer_id"],
        "first_name": raw["first_name"],
        "last_name": raw["last_name"],
        "email": raw["email"],
        "phone": raw.get("phone"),
        "address": raw.get("address"),
        "date_of_birth": dob,
        "account_balance": balance,
        "created_at": created,
    }


def upsert_customers(db: Session, customers: list[dict]) -> int:
    """Upsert customer records into PostgreSQL."""
    if not customers:
        return 0

    parsed = [parse_customer(c) for c in customers]

    stmt = insert(Customer).values(parsed)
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
    return len(parsed)


def run_ingestion(db: Session) -> int:
    """Full pipeline: fetch from Flask → upsert into PostgreSQL."""
    customers = fetch_all_customers()
    return upsert_customers(db, customers)
