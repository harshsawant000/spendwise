"""Database connection, schema initialization, and User model for SpendWise."""

from __future__ import annotations

import os
import sqlite3
from flask_login import UserMixin

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "spendwise.db")


class User(UserMixin):
    """Authenticated user entity for Flask-Login."""

    def __init__(
        self,
        id: int,
        username: str,
        full_name: str,
        monthly_budget: float,
        password_hash: str,
        created_at: str,
    ) -> None:
        self.id = id
        self.username = username
        self.full_name = full_name
        self.monthly_budget = monthly_budget
        self.password_hash = password_hash
        self.created_at = created_at

    def get_id(self) -> str:
        return str(self.id)


def db_connect(db_path: str | None = None) -> sqlite3.Connection:
    """Open SQLite connection with row factory and foreign keys enabled."""
    path = db_path or os.environ.get("SPENDWISE_DB", DEFAULT_DB_PATH)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str | None = None) -> None:
    """Initialize SpendWise database tables if they do not exist."""
    conn = db_connect(db_path)
    try:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    full_name TEXT NOT NULL DEFAULT '',
                    monthly_budget REAL NOT NULL DEFAULT 10000,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    tx_type TEXT NOT NULL DEFAULT 'expense',
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    payment_mode TEXT NOT NULL DEFAULT 'UPI',
                    tx_date TEXT NOT NULL,
                    notes TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS category_budgets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    category TEXT NOT NULL,
                    limit_amount REAL NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE (user_id, category),
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS bills (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    title TEXT NOT NULL,
                    amount REAL NOT NULL,
                    due_date TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    paid_at TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
                """
            )
    finally:
        conn.close()


def get_user_by_id(user_id: int, db_path: str | None = None) -> User | None:
    """Fetch User by primary key."""
    conn = db_connect(db_path)
    try:
        row = conn.execute(
            """
            SELECT id, username, full_name, monthly_budget, password_hash, created_at
            FROM users WHERE id = ?
            """,
            (user_id,),
        ).fetchone()
        if row is None:
            return None
        return User(
            id=row["id"],
            username=row["username"],
            full_name=row["full_name"],
            monthly_budget=row["monthly_budget"],
            password_hash=row["password_hash"],
            created_at=row["created_at"],
        )
    finally:
        conn.close()
