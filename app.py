"""SpendWise — Personal & Hostel Expense & Budget Tracker (Flask App)."""

from __future__ import annotations

import os
import sqlite3
from datetime import date, datetime, timedelta
from typing import Any

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    url_for,
)
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from werkzeug.security import check_password_hash, generate_password_hash

from db import db_connect, get_user_by_id, init_db
from utils import (
    EXPENSE_CATEGORIES,
    INCOME_CATEGORIES,
    PAYMENT_MODES,
    bill_urgency,
    budget_status,
    build_csv_export,
    build_pdf_statement,
    summarize_transactions,
)


def create_app(db_path: str | None = None) -> Flask:
    """Create and configure the SpendWise Flask application."""
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "SPENDWISE_SECRET", "spendwise-dev-secret-key"
    )
    if db_path:
        app.config["DB_PATH"] = db_path

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.login_message = "Please log in to access SpendWise."
    login_manager.login_message_category = "warning"
    login_manager.init_app(app)

    def get_db() -> sqlite3.Connection:
        return db_connect(app.config.get("DB_PATH"))

    init_db(app.config.get("DB_PATH"))

    @login_manager.user_loader
    def load_user(user_id: str):
        try:
            uid = int(user_id)
        except ValueError:
            return None
        return get_user_by_id(uid, app.config.get("DB_PATH"))

    def fetch_transactions(
        user_id: int,
        tx_type: str | None = None,
        category: str | None = None,
        search: str | None = None,
        days_window: int | None = None,
    ) -> list[dict[str, Any]]:
        query = "SELECT * FROM transactions WHERE user_id = ?"
        params: list[Any] = [user_id]

        if tx_type in {"expense", "income"}:
            query += " AND tx_type = ?"
            params.append(tx_type)
        if category and category != "all":
            query += " AND category = ?"
            params.append(category)
        if search:
            query += " AND (LOWER(title) LIKE ? OR LOWER(notes) LIKE ?)"
            pattern = f"%{search.lower()}%"
            params.extend([pattern, pattern])
        if days_window is not None:
            since = (date.today() - timedelta(days=days_window)).isoformat()
            query += " AND tx_date >= ?"
            params.append(since)

        query += " ORDER BY tx_date DESC, id DESC"
        conn = get_db()
        try:
            rows = conn.execute(query, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def fetch_bills(user_id: int) -> list[dict[str, Any]]:
        conn = get_db()
        try:
            rows = conn.execute(
                "SELECT * FROM bills WHERE user_id = ? ORDER BY status ASC, due_date ASC",
                (user_id,),
            ).fetchall()
            result = []
            for r in rows:
                dleft, urgency = bill_urgency(r["due_date"], r["status"])
                item = dict(r)
                item["days_left"] = dleft
                item["urgency"] = urgency
                result.append(item)
            return result
        finally:
            conn.close()

    # ------------------------------------------------------------------
    # Authentication Routes
    # ------------------------------------------------------------------
    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            full_name = request.form.get("full_name", "").strip() or username
            password = request.form.get("password", "")
            budget_raw = request.form.get("monthly_budget", "10000").strip() or "10000"

            if not username or not password:
                flash("Username and password are required.", "danger")
                return render_template("register.html"), 400
            if len(password) < 4:
                flash("Password must be at least 4 characters.", "danger")
                return render_template("register.html"), 400
            try:
                monthly_budget = float(budget_raw)
                if monthly_budget <= 0:
                    raise ValueError
            except ValueError:
                flash("Monthly budget must be a positive number.", "danger")
                return render_template("register.html"), 400

            password_hash = generate_password_hash(password)
            created_at = datetime.now().isoformat(timespec="seconds")

            conn = get_db()
            try:
                with conn:
                    conn.execute(
                        """
                        INSERT INTO users (username, full_name, monthly_budget, password_hash, created_at)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (username, full_name, monthly_budget, password_hash, created_at),
                    )
            except sqlite3.IntegrityError:
                flash("Username already exists. Please choose another.", "danger")
                return render_template("register.html"), 409
            finally:
                conn.close()

            flash("Account created successfully! Please log in.", "success")
            return redirect(url_for("login"))

        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            if not username or not password:
                flash("Invalid username or password", "danger")
                return render_template("login.html"), 401

            conn = get_db()
            try:
                row = conn.execute(
                    "SELECT id, password_hash FROM users WHERE username = ?",
                    (username,),
                ).fetchone()
            finally:
                conn.close()

            if row and check_password_hash(row["password_hash"], password):
                user = get_user_by_id(row["id"], app.config.get("DB_PATH"))
                if user:
                    login_user(user)
                    flash("Login successful!", "success")
                    return redirect(url_for("dashboard"))

            flash("Invalid username or password", "danger")
            return render_template("login.html"), 401

        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "info")
        return redirect(url_for("login"))

    # ------------------------------------------------------------------
    # Dashboard & Demo Seeder
    # ------------------------------------------------------------------
    @app.route("/dashboard")
    @login_required
    def dashboard():
        all_tx = fetch_transactions(current_user.id)
        summary = summarize_transactions(all_tx)
        budget_pct, budget_color = budget_status(
            summary["total_expense"], current_user.monthly_budget
        )
        remaining_budget = round(
            current_user.monthly_budget - summary["total_expense"], 2
        )
        bills = [b for b in fetch_bills(current_user.id) if b["status"] == "pending"]

        return render_template(
            "dashboard.html",
            summary=summary,
            budget_pct=budget_pct,
            budget_color=budget_color,
            remaining_budget=remaining_budget,
            recent_tx=all_tx[:6],
            pending_bills=bills[:5],
        )

    @app.route("/seed_demo", methods=["POST"])
    @login_required
    def seed_demo():
        today = date.today()
        now_iso = datetime.now().isoformat(timespec="seconds")
        demo_tx = [
            ("Monthly Allowance", "income", "Allowance", 12000.0, "Net Banking", (today - timedelta(days=10)).isoformat(), "Parent transfer"),
            ("Hostel Mess Fee", "expense", "Food & Mess", 3200.0, "UPI", (today - timedelta(days=8)).isoformat(), "Monthly mess plan"),
            ("College Bus Pass", "expense", "Transport", 650.0, "UPI", (today - timedelta(days=6)).isoformat(), "Monthly pass"),
            ("Python & ML Reference Book", "expense", "Books & Study", 890.0, "Debit Card", (today - timedelta(days=4)).isoformat(), "Semester study material"),
            ("Hostel Wi-Fi Recharge", "expense", "Utilities & Wi-Fi", 599.0, "UPI", (today - timedelta(days=3)).isoformat(), "100 Mbps plan"),
            ("Groceries & Fruits", "expense", "Food & Mess", 740.0, "Cash", (today - timedelta(days=2)).isoformat(), "Weekly snacks"),
            ("Freelance Mini Logo Task", "income", "Freelance", 1500.0, "UPI", (today - timedelta(days=1)).isoformat(), "Side project"),
            ("Medical First Aid Kit", "expense", "Health", 320.0, "UPI", today.isoformat(), "Pharmacy purchase"),
        ]
        demo_bills = [
            ("Hostel Room Rent", 4500.0, (today + timedelta(days=2)).isoformat(), "pending"),
            ("Electricity Bill Split", 480.0, (today + timedelta(days=6)).isoformat(), "pending"),
            ("Mobile Data Plan", 299.0, (today - timedelta(days=1)).isoformat(), "pending"),
        ]

        conn = get_db()
        try:
            with conn:
                for row in demo_tx:
                    conn.execute(
                        """
                        INSERT INTO transactions (
                            user_id, title, tx_type, category, amount, payment_mode, tx_date, notes, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (current_user.id, *row, now_iso),
                    )
                for title, amt, due, st in demo_bills:
                    conn.execute(
                        """
                        INSERT INTO bills (user_id, title, amount, due_date, status, created_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (current_user.id, title, amt, due, st, now_iso),
                    )
                conn.execute(
                    """
                    INSERT OR IGNORE INTO category_budgets (user_id, category, limit_amount, created_at)
                    VALUES (?, 'Food & Mess', 4500, ?), (?, 'Transport', 1200, ?), (?, 'Books & Study', 1500, ?)
                    """,
                    (current_user.id, now_iso, current_user.id, now_iso, current_user.id, now_iso),
                )
        finally:
            conn.close()

        flash("Loaded sample transactions, budgets, and bills!", "success")
        return redirect(url_for("dashboard"))

    # ------------------------------------------------------------------
    # Transactions CRUD
    # ------------------------------------------------------------------
    @app.route("/transactions")
    @login_required
    def transactions_list():
        tx_type = request.args.get("type", "all").lower()
        category = request.args.get("category", "all")
        search = request.args.get("q", "").strip()
        transactions = fetch_transactions(
            current_user.id, tx_type=tx_type, category=category, search=search
        )
        all_categories = sorted(set(EXPENSE_CATEGORIES + INCOME_CATEGORIES))
        summary = summarize_transactions(transactions)
        return render_template(
            "transactions.html",
            transactions=transactions,
            summary=summary,
            current_type=tx_type,
            current_category=category,
            search_query=search,
            categories=all_categories,
        )

    @app.route("/transactions/add", methods=["GET", "POST"])
    @login_required
    def add_transaction():
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            tx_type = request.form.get("tx_type", "expense").strip().lower()
            category = request.form.get("category", "").strip()
            amount_raw = request.form.get("amount", "").strip()
            payment_mode = request.form.get("payment_mode", "UPI").strip() or "UPI"
            tx_date = request.form.get("tx_date", "").strip()
            notes = request.form.get("notes", "").strip()

            if tx_type not in {"expense", "income"}:
                tx_type = "expense"

            if not title or not category or not amount_raw or not tx_date:
                flash("Title, category, amount, and date are required.", "danger")
                return (
                    render_template(
                        "add_transaction.html",
                        expense_categories=EXPENSE_CATEGORIES,
                        income_categories=INCOME_CATEGORIES,
                        payment_modes=PAYMENT_MODES,
                        today=date.today().isoformat(),
                        form_data=request.form,
                    ),
                    400,
                )

            try:
                datetime.strptime(tx_date, "%Y-%m-%d")
            except ValueError:
                flash("Invalid date format. Use YYYY-MM-DD.", "danger")
                return (
                    render_template(
                        "add_transaction.html",
                        expense_categories=EXPENSE_CATEGORIES,
                        income_categories=INCOME_CATEGORIES,
                        payment_modes=PAYMENT_MODES,
                        today=date.today().isoformat(),
                        form_data=request.form,
                    ),
                    400,
                )

            try:
                amount = float(amount_raw)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                flash("Amount must be greater than 0.", "danger")
                return (
                    render_template(
                        "add_transaction.html",
                        expense_categories=EXPENSE_CATEGORIES,
                        income_categories=INCOME_CATEGORIES,
                        payment_modes=PAYMENT_MODES,
                        today=date.today().isoformat(),
                        form_data=request.form,
                    ),
                    400,
                )

            now_iso = datetime.now().isoformat(timespec="seconds")
            conn = get_db()
            try:
                with conn:
                    conn.execute(
                        """
                        INSERT INTO transactions (
                            user_id, title, tx_type, category, amount, payment_mode, tx_date, notes, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            current_user.id,
                            title,
                            tx_type,
                            category,
                            amount,
                            payment_mode,
                            tx_date,
                            notes,
                            now_iso,
                        ),
                    )
            finally:
                conn.close()

            flash(f"Recorded {tx_type}: '{title}'.", "success")
            return redirect(url_for("transactions_list"))

        return render_template(
            "add_transaction.html",
            expense_categories=EXPENSE_CATEGORIES,
            income_categories=INCOME_CATEGORIES,
            payment_modes=PAYMENT_MODES,
            today=date.today().isoformat(),
            form_data={},
        )

    @app.route("/transactions/<int:tx_id>/delete", methods=["POST"])
    @login_required
    def delete_transaction(tx_id: int):
        conn = get_db()
        try:
            with conn:
                cur = conn.execute(
                    "DELETE FROM transactions WHERE id = ? AND user_id = ?",
                    (tx_id, current_user.id),
                )
            if cur.rowcount == 0:
                flash("Transaction not found.", "danger")
                return redirect(url_for("transactions_list")), 404
        finally:
            conn.close()

        flash("Transaction deleted.", "info")
        return redirect(request.referrer or url_for("transactions_list"))

    # ------------------------------------------------------------------
    # Budgets & Bills
    # ------------------------------------------------------------------
    @app.route("/budgets", methods=["GET", "POST"])
    @login_required
    def budgets_page():
        conn = get_db()
        try:
            if request.method == "POST":
                action = request.form.get("action", "category")
                if action == "overall":
                    try:
                        new_budget = float(request.form.get("monthly_budget", "0"))
                        if new_budget <= 0:
                            raise ValueError
                    except ValueError:
                        flash("Overall budget must be positive.", "danger")
                        return redirect(url_for("budgets_page")), 400
                    with conn:
                        conn.execute(
                            "UPDATE users SET monthly_budget = ? WHERE id = ?",
                            (new_budget, current_user.id),
                        )
                    flash("Updated overall monthly budget.", "success")
                    return redirect(url_for("budgets_page"))

                category = request.form.get("category", "").strip()
                try:
                    limit_amount = float(request.form.get("limit_amount", "0"))
                    if not category or limit_amount <= 0:
                        raise ValueError
                except ValueError:
                    flash("Category and positive limit are required.", "danger")
                    return redirect(url_for("budgets_page")), 400

                now_iso = datetime.now().isoformat(timespec="seconds")
                with conn:
                    conn.execute(
                        """
                        INSERT INTO category_budgets (user_id, category, limit_amount, created_at)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT(user_id, category) DO UPDATE SET limit_amount = excluded.limit_amount
                        """,
                        (current_user.id, category, limit_amount, now_iso),
                    )
                flash(f"Saved budget limit for {category}.", "success")
                return redirect(url_for("budgets_page"))

            budget_rows = conn.execute(
                "SELECT * FROM category_budgets WHERE user_id = ? ORDER BY category ASC",
                (current_user.id,),
            ).fetchall()
        finally:
            conn.close()

        tx_list = fetch_transactions(current_user.id, tx_type="expense")
        spent_map: dict[str, float] = {}
        for t in tx_list:
            spent_map[t["category"]] = spent_map.get(t["category"], 0.0) + t["amount"]

        category_items = []
        for b in budget_rows:
            spent = round(spent_map.get(b["category"], 0.0), 2)
            pct, color = budget_status(spent, b["limit_amount"])
            category_items.append(
                {
                    "id": b["id"],
                    "category": b["category"],
                    "limit_amount": b["limit_amount"],
                    "spent": spent,
                    "pct": pct,
                    "color": color,
                }
            )

        return render_template(
            "budgets.html",
            categories=EXPENSE_CATEGORIES,
            category_items=category_items,
            monthly_budget=current_user.monthly_budget,
        )

    @app.route("/bills", methods=["GET", "POST"])
    @login_required
    def bills_page():
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            amount_raw = request.form.get("amount", "").strip()
            due_date = request.form.get("due_date", "").strip()

            if not title or not amount_raw or not due_date:
                flash("Bill title, amount, and due date are required.", "danger")
                return redirect(url_for("bills_page")), 400
            try:
                datetime.strptime(due_date, "%Y-%m-%d")
                amount = float(amount_raw)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                flash("Provide a valid amount and YYYY-MM-DD due date.", "danger")
                return redirect(url_for("bills_page")), 400

            now_iso = datetime.now().isoformat(timespec="seconds")
            conn = get_db()
            try:
                with conn:
                    conn.execute(
                        """
                        INSERT INTO bills (user_id, title, amount, due_date, status, created_at)
                        VALUES (?, ?, ?, ?, 'pending', ?)
                        """,
                        (current_user.id, title, amount, due_date, now_iso),
                    )
            finally:
                conn.close()

            flash(f"Added bill reminder '{title}'.", "success")
            return redirect(url_for("bills_page"))

        bills = fetch_bills(current_user.id)
        return render_template("bills.html", bills=bills, today=date.today().isoformat())

    @app.route("/bills/<int:bill_id>/mark_paid", methods=["POST"])
    @login_required
    def mark_bill_paid(bill_id: int):
        paid_at = datetime.now().isoformat(timespec="seconds")
        conn = get_db()
        try:
            with conn:
                cur = conn.execute(
                    "UPDATE bills SET status = 'paid', paid_at = ? WHERE id = ? AND user_id = ?",
                    (paid_at, bill_id, current_user.id),
                )
            if cur.rowcount == 0:
                flash("Bill not found.", "danger")
                return redirect(url_for("bills_page")), 404
        finally:
            conn.close()

        flash("Bill marked as paid!", "success")
        return redirect(url_for("bills_page"))

    @app.route("/bills/<int:bill_id>/delete", methods=["POST"])
    @login_required
    def delete_bill(bill_id: int):
        conn = get_db()
        try:
            with conn:
                cur = conn.execute(
                    "DELETE FROM bills WHERE id = ? AND user_id = ?",
                    (bill_id, current_user.id),
                )
            if cur.rowcount == 0:
                flash("Bill not found.", "danger")
                return redirect(url_for("bills_page")), 404
        finally:
            conn.close()

        flash("Bill deleted.", "info")
        return redirect(url_for("bills_page"))

    # ------------------------------------------------------------------
    # PDF & CSV Reports
    # ------------------------------------------------------------------
    @app.route("/report.pdf")
    @login_required
    def generate_report_pdf():
        period = request.args.get("period", "monthly").lower()
        if period not in {"weekly", "monthly"}:
            period = "monthly"
        window = 7 if period == "weekly" else 30
        transactions = fetch_transactions(current_user.id, days_window=window)
        if not transactions:
            transactions = fetch_transactions(current_user.id)
        pdf_buffer = build_pdf_statement(
            current_user.username,
            period,
            current_user.monthly_budget,
            transactions,
        )
        return send_file(
            pdf_buffer,
            as_attachment=True,
            download_name=f"spendwise_{period}_statement.pdf",
            mimetype="application/pdf",
        )

    @app.route("/export.csv")
    @login_required
    def export_csv():
        transactions = fetch_transactions(current_user.id)
        csv_buffer = build_csv_export(transactions)
        return send_file(
            csv_buffer,
            as_attachment=True,
            download_name="spendwise_transactions.csv",
            mimetype="text/csv",
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5050)
