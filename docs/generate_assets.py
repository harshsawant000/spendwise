"""Generate UML/Deployment diagrams and SpendWise UI screen figures."""

from __future__ import annotations

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)


def _setup_fig(w: float = 10, h: float = 5.6, title: str = ""):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("#ffffff")
    if title:
        ax.text(50, 96, title, ha="center", va="top", fontsize=12.5, fontweight="bold", color="#0f172a")
    return fig, ax


def _box(ax, x, y, w, h, text, fc="#eff6ff", ec="#1d4ed8", fontsize=8.5, bold=False, tc="#0f172a", align="center"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.6,rounding_size=1.6",
        facecolor=fc, edgecolor=ec, linewidth=1.35,
    )
    ax.add_patch(patch)
    tx = x + w / 2 if align == "center" else x + 1.8
    ax.text(
        tx, y + h / 2, text,
        ha=align, va="center",
        fontsize=fontsize,
        fontweight="bold" if bold else "normal",
        color=tc,
    )


def _arrow(ax, x1, y1, x2, y2, label="", color="#334155", style="->", ls="-"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle=style, color=color, lw=1.25, linestyle=ls),
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(
            mx, my + 1.3, label,
            ha="center", va="bottom", fontsize=7.4, color="#334155",
            bbox=dict(boxstyle="round,pad=0.15", fc="#ffffff", ec="none", alpha=0.88),
        )


def make_erd():
    fig, ax = _setup_fig(10, 5.6, "SpendWise — Entity Relationship Diagram (ERD)")
    _box(ax, 5, 44, 23, 32, "USERS\n-----------------\nPK id (INTEGER)\nusername (TEXT)\nfull_name (TEXT)\nmonthly_budget (REAL)\npassword_hash (TEXT)\ncreated_at (TEXT)", fc="#eff6ff", ec="#1d4ed8", fontsize=8)
    _box(ax, 39, 59, 27, 30, "TRANSACTIONS\n-----------------\nPK id (INTEGER)\nFK user_id -> users(id)\ntitle, tx_type, category\namount, payment_mode\ntx_date, notes\ncreated_at (TEXT)", fc="#f0fdf4", ec="#16a34a", fontsize=8)
    _box(ax, 39, 10, 27, 26, "CATEGORY_BUDGETS\n-----------------\nPK id (INTEGER)\nFK user_id -> users(id)\ncategory (TEXT)\nlimit_amount (REAL)\ncreated_at (TEXT)", fc="#fefce8", ec="#ca8a04", fontsize=8)
    _box(ax, 73, 35, 23, 28, "BILLS\n-----------------\nPK id (INTEGER)\nFK user_id -> users(id)\ntitle (TEXT)\namount (REAL)\ndue_date, status\npaid_at, created_at", fc="#fdf2f8", ec="#db2777", fontsize=8)

    _arrow(ax, 28, 67, 39, 74, "1 : M (records)")
    _arrow(ax, 28, 50, 39, 24, "1 : M (sets)")
    _arrow(ax, 28, 58, 73, 49, "1 : M (schedules)")
    fig.savefig(os.path.join(ASSETS_DIR, "fig_erd.png"), bbox_inches="tight")
    plt.close(fig)


def make_usecase():
    fig, ax = _setup_fig(10, 5.8, "SpendWise Expense & Budget Tracker — Use Case Diagram")
    _box(ax, 26, 6, 68, 83, "", fc="#f8fafc", ec="#334155")
    ax.text(60, 86.5, "SpendWise System Boundary", ha="center", va="top", fontsize=9.8, fontweight="bold")

    ax.add_patch(Circle((12, 62), 3.4, fc="#e2e8f0", ec="#334155", lw=1.4))
    ax.plot([12, 12], [58.6, 44], color="#334155", lw=1.5)
    ax.plot([7, 17], [53, 53], color="#334155", lw=1.5)
    ax.plot([12, 8], [44, 36], color="#334155", lw=1.5)
    ax.plot([12, 16], [44, 36], color="#334155", lw=1.5)
    ax.text(12, 31.5, "User / Student", ha="center", fontsize=8.8, fontweight="bold")

    cases = [
        (31, 74, "Register / Login / Logout"),
        (31, 62, "View Dashboard & Analytics"),
        (31, 50, "Add / Filter / Delete Transactions"),
        (31, 38, "Set Monthly & Category Budgets"),
        (31, 26, "Manage Bills & Mark Paid"),
        (31, 14, "Download PDF Statement & CSV"),
    ]
    for cx, cy, label in cases:
        _box(ax, cx, cy, 35, 8.2, label, fc="#eff6ff", ec="#2563eb", fontsize=8.2)
        _arrow(ax, 17, 52, cx, cy + 4.1)

    _box(ax, 73, 56, 18, 12, "Load Demo\nSample Data", fc="#f0fdf4", ec="#16a34a", fontsize=8)
    _arrow(ax, 73, 62, 66, 65, "<<extend>>", ls="--")
    _box(ax, 73, 24, 18, 12, "Session\nAuthentication", fc="#fefce8", ec="#ca8a04", fontsize=8)
    _arrow(ax, 66, 54, 73, 33, "<<include>>", ls="--")
    fig.savefig(os.path.join(ASSETS_DIR, "fig_usecase.png"), bbox_inches="tight")
    plt.close(fig)


def make_class():
    fig, ax = _setup_fig(10, 5.8, "Class Diagram — SpendWise Expense & Budget Tracker")
    _box(ax, 5, 56, 26, 32, "User (UserMixin)\n-----------------\n+id: int\n+username: str\n+full_name: str\n+monthly_budget: float\n-password_hash: str\n-----------------\n+get_id(): str", fc="#eff6ff", ec="#1d4ed8", fontsize=8)
    _box(ax, 38, 56, 28, 32, "Transaction\n-----------------\n+id: int\n+user_id: int\n+title: str\n+tx_type: str\n+category: str\n+amount: float\n+payment_mode: str\n+tx_date: date", fc="#f0fdf4", ec="#16a34a", fontsize=8)
    _box(ax, 71, 56, 24, 32, "Bill\n-----------------\n+id: int\n+user_id: int\n+title: str\n+amount: float\n+due_date: date\n+status: str\n-----------------\n+urgency(): tuple", fc="#fdf2f8", ec="#db2777", fontsize=8)
    _box(ax, 9, 10, 38, 30, "Flask Routes (Controller - app.py)\n-----------------\n+register(), +login(), +logout()\n+dashboard(), +seed_demo()\n+transactions_list(), +add_transaction()\n+budgets_page(), +bills_page()\n+generate_report_pdf(), +export_csv()", fc="#f8fafc", ec="#475569", fontsize=8)
    _box(ax, 54, 10, 38, 30, "Helper Utilities (utils.py & db.py)\n-----------------\n+db_connect(), +init_db()\n+budget_status(spent, limit): tuple\n+bill_urgency(due_date, status): tuple\n+summarize_transactions(txs): dict\n+build_pdf_statement(...): BytesIO", fc="#fefce8", ec="#ca8a04", fontsize=8)

    _arrow(ax, 31, 72, 38, 72, "1 owns 0..*")
    _arrow(ax, 31, 61, 71, 61, "")
    _arrow(ax, 28, 40, 18, 56, "CRUD")
    _arrow(ax, 47, 25, 54, 25, "uses")
    fig.savefig(os.path.join(ASSETS_DIR, "fig_class.png"), bbox_inches="tight")
    plt.close(fig)


def make_activity():
    fig, ax = _setup_fig(10, 5.8, "SpendWise — Activity Diagram")
    ax.add_patch(Circle((50, 88), 2.1, fc="#0f172a"))
    _box(ax, 35, 76, 30, 7, "Open SpendWise & Enter Credentials", fc="#eff6ff", ec="#2563eb", fontsize=8.3)
    _box(ax, 35, 63, 30, 7, "Verify Password Hash (Werkzeug)", fc="#fefce8", ec="#ca8a04", fontsize=8.3)
    _box(ax, 35, 50, 30, 7, "Load Dashboard Summary & Budget Status", fc="#f0fdf4", ec="#16a34a", fontsize=8.3)

    branches = [
        (4, 30, 20, 10, "Add Expense /\nIncome Entry"),
        (28, 30, 20, 10, "Configure Monthly /\nCategory Budgets"),
        (52, 30, 20, 10, "Schedule Bill /\nMark Paid"),
        (76, 30, 20, 10, "Export PDF\nStatement / CSV"),
    ]
    _arrow(ax, 50, 85.9, 50, 83)
    _arrow(ax, 50, 76, 50, 70)
    _arrow(ax, 50, 63, 50, 57)
    for bx, by, bw, bh, lbl in branches:
        _box(ax, bx, by, bw, bh, lbl, fc="#eff6ff", ec="#2563eb", fontsize=8)
        _arrow(ax, 50, 50, bx + bw / 2, by + bh)
        _arrow(ax, bx + bw / 2, by, 50, 18)

    _box(ax, 33, 10, 34, 8, "Save to SQLite (spendwise.db) & Refresh View", fc="#f0fdf4", ec="#16a34a", fontsize=8.2)
    fig.savefig(os.path.join(ASSETS_DIR, "fig_activity.png"), bbox_inches="tight")
    plt.close(fig)


def make_sequence():
    fig, ax = _setup_fig(10, 5.8, "SpendWise — System Sequence Diagram")
    actors = [(12, "User"), (36, "Browser UI"), (62, "Flask Server"), (88, "SQLite DB")]
    for ax_x, name in actors:
        _box(ax, ax_x - 8, 82, 16, 7, name, fc="#eff6ff", ec="#1d4ed8", fontsize=8.5, bold=True)
        ax.plot([ax_x, ax_x], [82, 10], color="#94a3b8", linestyle="--", lw=1.1)

    steps = [
        (74, 12, 36, "1. Enter Username & Password"),
        (68, 36, 62, "2. POST /login"),
        (62, 62, 88, "3. SELECT user & verify hash"),
        (54, 62, 36, "4. Redirect to /dashboard"),
        (46, 12, 36, "5. Add Transaction / Budget"),
        (40, 36, 62, "6. POST /transactions/add"),
        (34, 62, 88, "7. INSERT INTO transactions"),
        (24, 36, 62, "8. GET /report.pdf?period=monthly"),
        (18, 62, 88, "9. Fetch rows -> ReportLab PDF"),
        (12, 62, 12, "10. Download spendwise_monthly_statement.pdf"),
    ]
    for y, x1, x2, lbl in steps:
        _arrow(ax, x1, y, x2, y, lbl, color="#1e293b")
    fig.savefig(os.path.join(ASSETS_DIR, "fig_sequence.png"), bbox_inches="tight")
    plt.close(fig)


def make_deployment():
    fig, ax = _setup_fig(10, 4.8, "SpendWise — Deployment Diagram")
    _box(ax, 5, 58, 25, 24, "<<device>>\nUser Device\nWeb Browser\n(Chrome / Edge / Firefox)", fc="#ecfeff", ec="#0891b2", fontsize=8.2, bold=True)
    _box(ax, 38, 38, 56, 48, "", fc="#f8fafc", ec="#475569")
    ax.text(66, 83.5, "<<executionEnvironment>> Application Server (Python Runtime)", ha="center", va="top", fontsize=9, fontweight="bold")
    _box(ax, 41, 56, 50, 22, "Flask Web App (app.py + Flask-Login + ReportLab)\nAuth | Transactions | Budgets | Bills | PDF/CSV Export", fc="#eff6ff", ec="#2563eb", fontsize=8)
    _box(ax, 48, 41, 36, 11, "<<database>>\nSQLite DB File (spendwise.db)", fc="#f0fdf4", ec="#16a34a", fontsize=8.2, bold=True)

    _arrow(ax, 30, 70, 41, 68, "HTTP GET/POST\n& PDF Download")
    _arrow(ax, 66, 56, 66, 52, "SQLite Read/Write", style="<->")
    fig.savefig(os.path.join(ASSETS_DIR, "fig_deployment.png"), bbox_inches="tight")
    plt.close(fig)


def make_module_hierarchy():
    fig, ax = _setup_fig(10, 4.8, "SpendWise — Module Hierarchy Diagram")
    _box(ax, 35, 76, 30, 11, "SpendWise Web Application", fc="#0f172a", ec="#0f172a", tc="#ffffff", fontsize=9.2, bold=True)
    mods = [
        (4, 48, 20, 13, "1. Auth Module\n/register\n/login /logout"),
        (28, 48, 20, 13, "2. Transactions\n/transactions/add\nFilter & Delete"),
        (52, 48, 20, 13, "3. Budgets & Bills\n/budgets\n/bills & Mark Paid"),
        (76, 48, 20, 13, "4. Reports Module\n/report.pdf\n/export.csv"),
    ]
    for mx, my, mw, mh, txt in mods:
        _box(ax, mx, my, mw, mh, txt, fc="#eff6ff", ec="#2563eb", fontsize=8)
        _arrow(ax, 50, 76, mx + mw / 2, my + mh)
        _arrow(ax, mx + mw / 2, my, 50, 26)

    _box(ax, 23, 10, 54, 16, "Data & Utility Layer\ndb.py (SQLite: users, transactions, category_budgets, bills)\nutils.py (budget_status, bill_urgency, ReportLab PDF, CSV)", fc="#f0fdf4", ec="#16a34a", fontsize=8, bold=True)
    fig.savefig(os.path.join(ASSETS_DIR, "fig_module_hierarchy.png"), bbox_inches="tight")
    plt.close(fig)


def _draw_screen_frame(filename: str, title: str, nav_links: list[str], cards: list[tuple[str, str]], headers: list[str], rows: list[list[str]], badge_col: int = -1):
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("#07101f")

    _box(ax, 1, 90, 98, 8.5, "", fc="#0b1526", ec="#1e293b")
    ax.text(4, 94.2, "SpendWise", color="#ffffff", fontsize=11, fontweight="bold", va="center")
    ax.text(96, 94.2, "   ".join(nav_links), color="#cbd5e1", fontsize=7.6, ha="right", va="center")
    ax.text(4, 83, title, color="#f8fafc", fontsize=13.5, fontweight="bold", va="center")

    if cards:
        cw = 92 / len(cards) - 1.5
        for i, (lbl, val) in enumerate(cards):
            cx = 4 + i * (cw + 2)
            _box(ax, cx, 63, cw, 14, "", fc="#0d1829", ec="#1e293b")
            ax.text(cx + cw / 2, 72, val, color="#4ade80" if "+" in val or "Safe" in val else "#f8fafc", fontsize=11, fontweight="bold", ha="center", va="center")
            ax.text(cx + cw / 2, 66.5, lbl, color="#94a3b8", fontsize=7.6, ha="center", va="center")

    panel_top = 58 if cards else 76
    _box(ax, 4, 8, 92, panel_top - 8, "", fc="#0d1829", ec="#1e293b")
    col_x = [6 + i * (88 / len(headers)) for i in range(len(headers))]
    y = panel_top - 5
    for cx, h in zip(col_x, headers):
        ax.text(cx, y, h.upper(), color="#94a3b8", fontsize=7.6, fontweight="bold", va="center")
    y -= 2.5
    ax.plot([5.5, 94.5], [y, y], color="#1e293b", lw=1)
    y -= 4

    for r in rows:
        for idx, (cx, val) in enumerate(zip(col_x, r)):
            color = "#e2e8f0"
            if idx == badge_col:
                if val.startswith("+") or "Safe" in val or "Paid" in val:
                    color = "#4ade80"
                elif "Due" in val or "Warning" in val:
                    color = "#facc15"
                else:
                    color = "#fb7185"
            ax.text(cx, y, val, color=color, fontsize=8, va="center")
        y -= 5.8
        ax.plot([5.5, 94.5], [y + 2.8, y + 2.8], color="#152238", lw=0.6)

    ax.text(50, 3.2, "SpendWise — Personal & Hostel Expense & Budget Tracker", color="#64748b", fontsize=7.5, ha="center")
    fig.savefig(os.path.join(ASSETS_DIR, filename), bbox_inches="tight", facecolor="#07101f")
    plt.close(fig)


def make_screens():
    nav = ["Dashboard", "Add Entry", "Transactions", "Budgets", "Bills", "PDF Statement", "CSV", "Logout"]

    # Screen 1: Login Screen
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("#07101f")
    _box(ax, 27, 14, 46, 74, "", fc="#0d1829", ec="#1e293b")
    ax.text(32, 79, "Login", color="#ffffff", fontsize=16, fontweight="bold")
    ax.text(32, 71.5, "Welcome back. Sign in to track your expenses and budgets.", color="#94a3b8", fontsize=8.2)
    ax.text(32, 62, "Username", color="#e2e8f0", fontsize=8.8, fontweight="bold")
    _box(ax, 32, 52, 36, 7, "prapti@2026", fc="#f1f5f9", ec="#cbd5e1", tc="#0f172a", fontsize=9, align="left")
    ax.text(32, 44.5, "Password", color="#e2e8f0", fontsize=8.8, fontweight="bold")
    _box(ax, 32, 34.5, 36, 7, "••••••••••", fc="#f1f5f9", ec="#cbd5e1", tc="#0f172a", fontsize=9, align="left")
    _box(ax, 32, 21, 13, 7, "Login", fc="#16b368", ec="#16b368", tc="#ffffff", fontsize=8.8, bold=True)
    _box(ax, 47, 21, 14, 7, "Register", fc="#1e293b", ec="#334155", tc="#ffffff", fontsize=8.8, bold=True)
    ax.text(50, 5, "SpendWise — Personal & Hostel Expense & Budget Tracker", color="#64748b", fontsize=8, ha="center")
    fig.savefig(os.path.join(ASSETS_DIR, "fig_screen_login.png"), bbox_inches="tight", facecolor="#07101f")
    plt.close(fig)

    # Screen 2: Add Transaction Screen
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    fig.patch.set_facecolor("#07101f")
    _box(ax, 1, 90, 98, 8.5, "", fc="#0b1526", ec="#1e293b")
    ax.text(4, 94.2, "SpendWise", color="#ffffff", fontsize=11, fontweight="bold", va="center")
    ax.text(96, 94.2, "   ".join(nav), color="#cbd5e1", fontsize=7.6, ha="right", va="center")
    ax.text(18, 82, "Add Transaction", color="#ffffff", fontsize=14, fontweight="bold")
    _box(ax, 18, 12, 64, 65, "", fc="#0d1829", ec="#1e293b")
    ax.text(22, 70, "Type *", color="#e2e8f0", fontsize=8.5, fontweight="bold")
    _box(ax, 22, 61, 26, 6.5, "Expense", fc="#080f1c", ec="#334155", tc="#f8fafc", fontsize=8.5, align="left")
    ax.text(52, 70, "Date *", color="#e2e8f0", fontsize=8.5, fontweight="bold")
    _box(ax, 52, 61, 26, 6.5, "2026-12-18", fc="#080f1c", ec="#334155", tc="#f8fafc", fontsize=8.5, align="left")
    ax.text(22, 54, "Title / Description *", color="#e2e8f0", fontsize=8.5, fontweight="bold")
    _box(ax, 22, 45, 56, 6.5, "Hostel Mess Fee", fc="#080f1c", ec="#334155", tc="#f8fafc", fontsize=8.5, align="left")
    ax.text(22, 38, "Category *", color="#e2e8f0", fontsize=8.5, fontweight="bold")
    _box(ax, 22, 29, 26, 6.5, "Food & Mess", fc="#080f1c", ec="#334155", tc="#f8fafc", fontsize=8.5, align="left")
    ax.text(52, 38, "Amount (Rs.) *", color="#e2e8f0", fontsize=8.5, fontweight="bold")
    _box(ax, 52, 29, 26, 6.5, "3200.00", fc="#080f1c", ec="#334155", tc="#f8fafc", fontsize=8.5, align="left")
    _box(ax, 22, 17, 16, 7, "Save Entry", fc="#16b368", ec="#16b368", tc="#ffffff", fontsize=8.6, bold=True)
    _box(ax, 40, 17, 13, 7, "Cancel", fc="#1e293b", ec="#334155", tc="#ffffff", fontsize=8.6, bold=True)
    fig.savefig(os.path.join(ASSETS_DIR, "fig_screen_add.png"), bbox_inches="tight", facecolor="#07101f")
    plt.close(fig)

    # Screen 3: Dashboard Screen (7 valid records)
    _draw_screen_frame(
        "fig_screen_dashboard.png",
        "Dashboard (prapti@2026 • Monthly Budget: Rs.10,000.00)",
        nav,
        [
            ("Total Income", "+Rs.13,500.00"),
            ("Total Spent", "Rs.6,399.00"),
            ("Budget Remaining", "Rs.3,601.00"),
            ("Budget Used", "64.0% (Safe)"),
        ],
        ["Date", "Title", "Category", "Mode", "Amount"],
        [
            ["2026-12-18", "Medical First Aid Kit", "Health", "UPI", "-Rs.320.00"],
            ["2026-12-17", "Freelance Logo Task", "Freelance", "UPI", "+Rs.1,500.00"],
            ["2026-12-16", "Groceries & Fruits", "Food & Mess", "Cash", "-Rs.740.00"],
            ["2026-12-15", "Hostel Wi-Fi Recharge", "Utilities", "UPI", "-Rs.599.00"],
            ["2026-12-14", "Python & ML Book", "Books & Study", "Debit", "-Rs.890.00"],
            ["2026-12-12", "College Bus Pass", "Transport", "UPI", "-Rs.650.00"],
            ["2026-12-10", "Hostel Mess Fee", "Food & Mess", "UPI", "-Rs.3,200.00"],
        ],
        badge_col=4,
    )

    # Screen 4: Budgets & Bills Screen
    _draw_screen_frame(
        "fig_screen_bills_budgets.png",
        "Budgets & Scheduled Bills",
        nav,
        [
            ("Food & Mess Cap", "87.6% Warning"),
            ("Transport Cap", "54.2% Safe"),
            ("Books & Study Cap", "59.3% Safe"),
            ("Pending Bills", "3 Scheduled"),
        ],
        ["Bill / Budget Item", "Category / Due", "Limit / Amount", "Mode / Note", "Status"],
        [
            ["Hostel Room Rent", "2026-12-20", "Rs.4,500.00", "Hostel Rent", "Due in 2d"],
            ["Electricity Bill Split", "2026-12-24", "Rs.480.00", "Utilities", "Safe (6d)"],
            ["Mobile Data Plan", "2026-12-17", "Rs.299.00", "Recharge", "Overdue (-1d)"],
            ["Food & Mess Budget", "Monthly Cap", "Rs.4,500.00", "Spent: 3,940", "Warning (87.6%)"],
            ["Transport Budget", "Monthly Cap", "Rs.1,200.00", "Spent: 650", "Safe (54.2%)"],
            ["Books & Study Budget", "Monthly Cap", "Rs.1,500.00", "Spent: 890", "Safe (59.3%)"],
        ],
        badge_col=4,
    )


if __name__ == "__main__":
    make_erd()
    make_usecase()
    make_class()
    make_activity()
    make_sequence()
    make_deployment()
    make_module_hierarchy()
    make_screens()
    print("Generated all SpendWise report assets.")
