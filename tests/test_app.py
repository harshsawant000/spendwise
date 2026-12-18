"""Unit and integration tests for SpendWise Expense & Budget Tracker."""

from __future__ import annotations

import os
import sys
from datetime import date, timedelta

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from db import db_connect
from utils import bill_urgency, budget_status, summarize_transactions


@pytest.fixture()
def client(tmp_path):
    db_file = str(tmp_path / "test_spendwise.db")
    application = create_app(db_path=db_file)
    application.config["TESTING"] = True
    with application.test_client() as test_client:
        yield test_client, db_file


def register_and_login(client, username="prapti", password="secret"):
    client.post(
        "/register",
        data={
            "full_name": "Prapti Sawant",
            "username": username,
            "monthly_budget": "10000",
            "password": password,
        },
        follow_redirects=True,
    )
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


# --- Unit Tests ---

def test_budget_status_thresholds():
    assert budget_status(5000, 10000) == (50.0, "safe")
    assert budget_status(7500, 10000) == (75.0, "warning")
    assert budget_status(10000, 10000) == (100.0, "exceeded")
    assert budget_status(12000, 10000) == (120.0, "exceeded")


def test_bill_urgency_states():
    today = date.today()
    assert bill_urgency((today - timedelta(days=1)).isoformat(), "pending")[1] == "exceeded"
    assert bill_urgency((today + timedelta(days=2)).isoformat(), "pending")[1] == "warning"
    assert bill_urgency((today + timedelta(days=7)).isoformat(), "pending")[1] == "safe"
    assert bill_urgency((today - timedelta(days=5)).isoformat(), "paid")[1] == "safe"


def test_summarize_transactions():
    tx = [
        {"tx_type": "income", "category": "Allowance", "amount": 10000},
        {"tx_type": "expense", "category": "Food & Mess", "amount": 3000},
        {"tx_type": "expense", "category": "Transport", "amount": 500},
    ]
    summary = summarize_transactions(tx)
    assert summary["total_income"] == 10000.0
    assert summary["total_expense"] == 3500.0
    assert summary["net_balance"] == 6500.0
    assert summary["category_breakdown"][0]["category"] == "Food & Mess"


# --- Integration & Acceptance Tests (TC01 - TC12) ---

def test_auth_hashing_and_login(client):
    test_client, db_file = client
    resp = test_client.post(
        "/register",
        data={
            "full_name": "Prapti Sawant",
            "username": "prapti",
            "monthly_budget": "10000",
            "password": "password123",
        },
        follow_redirects=True,
    )
    assert b"Account created successfully" in resp.data

    conn = db_connect(db_file)
    row = conn.execute("SELECT password_hash FROM users WHERE username = 'prapti'").fetchone()
    conn.close()
    assert row is not None and row["password_hash"] != "password123"

    bad = test_client.post(
        "/login",
        data={"username": "prapti", "password": "wrong"},
        follow_redirects=True,
    )
    assert b"Invalid username or password" in bad.data

    ok = test_client.post(
        "/login",
        data={"username": "prapti", "password": "password123"},
        follow_redirects=True,
    )
    assert ok.status_code == 200
    assert b"Dashboard" in ok.data


def test_transactions_validation_budgets_bills_and_exports(client):
    test_client, db_file = client
    register_and_login(test_client, "student1", "pass123")

    today_str = date.today().isoformat()

    # Validation checks
    assert test_client.post("/transactions/add", data={"title": "", "amount": "100"}).status_code == 400
    assert (
        test_client.post(
            "/transactions/add",
            data={"title": "Snack", "tx_type": "expense", "category": "Food & Mess", "amount": "-50", "tx_date": today_str},
        ).status_code
        == 400
    )

    # Seed demo (8 transactions + 3 bills + 3 category budgets)
    seed_resp = test_client.post("/seed_demo", follow_redirects=True)
    assert b"Loaded sample transactions" in seed_resp.data
    assert b"Hostel Mess Fee" in test_client.get("/transactions").data

    # Filter & search
    search_resp = test_client.get("/transactions?type=expense&q=Mess")
    assert b"Hostel Mess Fee" in search_resp.data
    assert b"Monthly Allowance" not in search_resp.data

    # Budgets page & update
    b_resp = test_client.post(
        "/budgets",
        data={"action": "category", "category": "Transport", "limit_amount": "1000"},
        follow_redirects=True,
    )
    assert b"Saved budget limit for Transport" in b_resp.data

    # Bills mark paid
    conn = db_connect(db_file)
    bill_id = conn.execute("SELECT id FROM bills LIMIT 1").fetchone()["id"]
    tx_id = conn.execute("SELECT id FROM transactions LIMIT 1").fetchone()["id"]
    conn.close()

    paid_resp = test_client.post(f"/bills/{bill_id}/mark_paid", follow_redirects=True)
    assert b"Bill marked as paid" in paid_resp.data

    # Delete transaction
    del_resp = test_client.post(f"/transactions/{tx_id}/delete", follow_redirects=True)
    assert b"Transaction deleted" in del_resp.data

    # PDF & CSV exports
    pdf_weekly = test_client.get("/report.pdf?period=weekly")
    assert pdf_weekly.status_code == 200 and pdf_weekly.data.startswith(b"%PDF")

    pdf_monthly = test_client.get("/report.pdf?period=monthly")
    assert pdf_monthly.status_code == 200 and pdf_monthly.data.startswith(b"%PDF")

    csv_resp = test_client.get("/export.csv")
    assert csv_resp.status_code == 200 and b"Date,Title,Type,Category,Amount" in csv_resp.data


def test_user_isolation(client):
    test_client, db_file = client
    register_and_login(test_client, "user_a", "pass123")
    test_client.post(
        "/transactions/add",
        data={
            "title": "Private Expense",
            "tx_type": "expense",
            "category": "Other",
            "amount": "999",
            "tx_date": date.today().isoformat(),
        },
        follow_redirects=True,
    )
    test_client.get("/logout", follow_redirects=True)

    conn = db_connect(db_file)
    tx_id = conn.execute("SELECT id FROM transactions WHERE title = 'Private Expense'").fetchone()["id"]
    conn.close()

    register_and_login(test_client, "user_b", "pass123")
    assert b"Private Expense" not in test_client.get("/transactions").data
    assert test_client.post(f"/transactions/{tx_id}/delete").status_code == 404
