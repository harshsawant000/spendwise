"""Core helper utilities: budget metrics, bill urgency, CSV & PDF reports."""

from __future__ import annotations

import csv
import io
from collections import defaultdict
from datetime import date, datetime
from typing import Any

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

EXPENSE_CATEGORIES = [
    "Food & Mess",
    "Hostel & Rent",
    "Transport",
    "Books & Study",
    "Utilities & Wi-Fi",
    "Shopping",
    "Health",
    "Entertainment",
    "Other",
]

INCOME_CATEGORIES = [
    "Allowance",
    "Scholarship",
    "Freelance",
    "Salary",
    "Refund",
    "Other",
]

PAYMENT_MODES = ["UPI", "Cash", "Debit Card", "Credit Card", "Net Banking"]


def budget_status(spent: float, limit_amount: float) -> tuple[float, str]:
    """Return (percent_used, status_color) for a budget limit."""
    if limit_amount <= 0:
        return (0.0, "safe") if spent <= 0 else (100.0, "exceeded")
    pct = round((spent / limit_amount) * 100, 1)
    if pct >= 100:
        return pct, "exceeded"
    if pct >= 75:
        return pct, "warning"
    return pct, "safe"


def bill_urgency(due_date_str: str, status: str) -> tuple[int, str]:
    """Return (days_until_due, urgency_color) for a bill."""
    due = datetime.strptime(due_date_str, "%Y-%m-%d").date()
    dleft = (due - date.today()).days
    if status == "paid":
        return dleft, "safe"
    if dleft < 0:
        return dleft, "exceeded"
    if dleft <= 3:
        return dleft, "warning"
    return dleft, "safe"


def summarize_transactions(transactions: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute income, expense, net balance, and category breakdown."""
    total_income = sum(t["amount"] for t in transactions if t["tx_type"] == "income")
    total_expense = sum(t["amount"] for t in transactions if t["tx_type"] == "expense")
    by_category: dict[str, float] = defaultdict(float)
    for t in transactions:
        if t["tx_type"] == "expense":
            by_category[t["category"]] += t["amount"]

    sorted_categories = sorted(by_category.items(), key=lambda x: x[1], reverse=True)
    return {
        "total_income": round(total_income, 2),
        "total_expense": round(total_expense, 2),
        "net_balance": round(total_income - total_expense, 2),
        "category_breakdown": [
            {"category": cat, "amount": round(amt, 2)} for cat, amt in sorted_categories
        ],
    }


def build_csv_export(transactions: list[dict[str, Any]]) -> io.BytesIO:
    """Export transactions list to an in-memory CSV buffer."""
    text_buf = io.StringIO()
    writer = csv.writer(text_buf)
    writer.writerow(["Date", "Title", "Type", "Category", "Amount", "Payment Mode", "Notes"])
    for t in transactions:
        writer.writerow(
            [
                t["tx_date"],
                t["title"],
                t["tx_type"],
                t["category"],
                f"{t['amount']:.2f}",
                t["payment_mode"],
                t["notes"],
            ]
        )
    byte_buf = io.BytesIO(text_buf.getvalue().encode("utf-8"))
    byte_buf.seek(0)
    return byte_buf


def build_pdf_statement(
    username: str,
    period: str,
    monthly_budget: float,
    transactions: list[dict[str, Any]],
) -> io.BytesIO:
    """Generate a downloadable ReportLab PDF financial statement."""
    norm_period = "Monthly" if period.lower() == "monthly" else "Weekly"
    summary = summarize_transactions(transactions)
    pct, _ = budget_status(summary["total_expense"], monthly_budget)

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    def draw_header(y_pos: int) -> int:
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(45, y_pos, "SpendWise — Expense & Budget Statement")
        y_pos -= 20

        pdf.setFont("Helvetica", 10)
        generated_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pdf.drawString(45, y_pos, f"Period: {norm_period}   |   Account: {username}")
        y_pos -= 14
        pdf.drawString(45, y_pos, f"Generated On: {generated_str}")
        y_pos -= 18

        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(
            45,
            y_pos,
            (
                f"Income: Rs.{summary['total_income']:,.2f}  |  "
                f"Expense: Rs.{summary['total_expense']:,.2f}  |  "
                f"Budget: Rs.{monthly_budget:,.2f} ({pct}%)"
            ),
        )
        y_pos -= 14
        pdf.line(45, y_pos, width - 45, y_pos)
        y_pos -= 18

        pdf.setFont("Helvetica-Bold", 9.5)
        pdf.drawString(45, y_pos, "Date")
        pdf.drawString(115, y_pos, "Title")
        pdf.drawString(265, y_pos, "Category")
        pdf.drawString(365, y_pos, "Type")
        pdf.drawString(420, y_pos, "Mode")
        pdf.drawRightString(width - 45, y_pos, "Amount (Rs.)")
        y_pos -= 8
        pdf.line(45, y_pos, width - 45, y_pos)
        return y_pos - 16

    y = draw_header(int(height) - 50)
    pdf.setFont("Helvetica", 9.2)

    if not transactions:
        pdf.drawString(45, y, "No transactions recorded for this period.")
    else:
        for tx in transactions:
            if y < 60:
                pdf.showPage()
                y = draw_header(int(height) - 50)
                pdf.setFont("Helvetica", 9.2)

            pdf.drawString(45, y, str(tx["tx_date"]))
            pdf.drawString(115, y, str(tx["title"])[:26])
            pdf.drawString(265, y, str(tx["category"])[:16])
            pdf.drawString(365, y, str(tx["tx_type"]).capitalize())
            pdf.drawString(420, y, str(tx["payment_mode"])[:12])
            sign = "+" if tx["tx_type"] == "income" else "-"
            pdf.drawRightString(width - 45, y, f"{sign}{tx['amount']:,.2f}")
            y -= 16

    pdf.save()
    buffer.seek(0)
    return buffer
