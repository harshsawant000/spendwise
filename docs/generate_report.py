"""Generate SpendWise Mini Project Report (PDF & DOCX) matching the exact 9-chapter format."""

from __future__ import annotations

import os
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.flowables import Flowable

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
PDF_OUT = os.path.join(BASE_DIR, "SpendWise_Mini_Project_Report.pdf")
DOCX_OUT = os.path.join(BASE_DIR, "SpendWise_Mini_Project_Report.docx")

FRONT_MATTER_PAGES = 4


class SectionMarker(Flowable):
    """Records the body page number (1-indexed starting at Chapter 1)."""

    def __init__(self, key: str, registry: dict[str, int]) -> None:
        super().__init__()
        self.key = key
        self.registry = registry
        self.width = 0
        self.height = 0

    def draw(self) -> None:
        pdf_page = self.canv.getPageNumber()
        body_page = pdf_page - FRONT_MATTER_PAGES if pdf_page > FRONT_MATTER_PAGES else pdf_page
        if self.key not in self.registry:
            self.registry[self.key] = body_page


INDEX_SPEC = [
    ("1", "Introduction", "sec_1", True),
    ("1.1", "Abstract", "sec_1_1", False),
    ("1.2", "Existing System and Need for the System", "sec_1_2", False),
    ("1.3", "Scope of the Proposed System", "sec_1_3", False),
    ("1.4", "Operating Environment – Hardware and Software", "sec_1_4", False),
    ("1.5", "Brief Description of Technology Used (Frontend, Backend, Database)", "sec_1_5", False),
    ("2", "Proposed System", "sec_2", True),
    ("2.1", "Feasibility Study (Technical, Economic & Operational)", "sec_2_1", False),
    ("2.2", "Objectives of the Proposed System", "sec_2_2", False),
    ("2.3", "Users of the System", "sec_2_3", False),
    ("3", "System Analysis & Design", "sec_3", True),
    ("3.1", "System Requirements (Functional and Non-Functional Requirements)", "sec_3_1", False),
    ("3.2", "Entity Relationship Diagram (ERD)", "sec_3_2", False),
    ("3.3", "Table Design (users, transactions, category_budgets, bills)", "sec_3_3", False),
    ("3.4", "Use Case Diagram", "sec_3_4", False),
    ("3.5", "Class Diagram", "sec_3_5", False),
    ("3.6", "Activity Diagram", "sec_3_6", False),
    ("3.7", "Sequence Diagram", "sec_3_7", False),
    ("3.8", "Deployment Diagram & Module Hierarchy Diagram", "sec_3_8", False),
    ("3.9", "Sample Input and Output Screens", "sec_3_9", False),
    ("4", "Implementation (Coding)", "sec_4", True),
    ("4.1", "Algorithms (Budget Status, Login, Bill Urgency, PDF Statement)", "sec_4_1", False),
    ("4.2", "Sample Code (Key Code Snippets)", "sec_4_2", False),
    ("5", "Testing", "sec_5", True),
    ("5.1", "Test Strategy", "sec_5_1", False),
    ("5.2", "Unit Test Plan", "sec_5_2", False),
    ("5.3", "Acceptance Test Plan", "sec_5_3", False),
    ("5.4", "Test Cases / Test Script", "sec_5_4", False),
    ("6", "Limitations of the Proposed System", "sec_6", True),
    ("7", "Proposed Enhancements (Future Enhancements)", "sec_7", True),
    ("8", "Conclusion", "sec_8", True),
    ("9", "References / Bibliography", "sec_9", True),
]


def _styles():
    base = getSampleStyleSheet()
    return {
        "cover_bold": ParagraphStyle("cover_bold", parent=base["Normal"], fontName="Times-Bold", fontSize=12.5, leading=20, alignment=TA_CENTER),
        "cover_title": ParagraphStyle("cover_title", parent=base["Normal"], fontName="Times-Bold", fontSize=20, leading=26, alignment=TA_CENTER, textColor=colors.HexColor("#dc2626"), spaceBefore=6, spaceAfter=10),
        "cover_norm": ParagraphStyle("cover_norm", parent=base["Normal"], fontName="Times-Roman", fontSize=12, leading=18, alignment=TA_CENTER),
        "front_title": ParagraphStyle("front_title", parent=base["Normal"], fontName="Times-Bold", fontSize=16, leading=22, alignment=TA_CENTER, spaceAfter=16),
        "chapter": ParagraphStyle("chapter", parent=base["Normal"], fontName="Times-Bold", fontSize=14.5, leading=20, alignment=TA_CENTER, spaceBefore=4, spaceAfter=12),
        "h2": ParagraphStyle("h2", parent=base["Normal"], fontName="Times-Bold", fontSize=13, leading=18, alignment=TA_LEFT, spaceBefore=10, spaceAfter=6),
        "h3": ParagraphStyle("h3", parent=base["Normal"], fontName="Times-Bold", fontSize=11.5, leading=16, alignment=TA_LEFT, spaceBefore=8, spaceAfter=4),
        "body": ParagraphStyle("body", parent=base["Normal"], fontName="Times-Roman", fontSize=11.5, leading=17, alignment=TA_JUSTIFY, spaceAfter=7),
        "italic_body": ParagraphStyle("italic_body", parent=base["Normal"], fontName="Times-Italic", fontSize=11.5, leading=18, alignment=TA_JUSTIFY, spaceAfter=8),
        "bullet": ParagraphStyle("bullet", parent=base["Normal"], fontName="Times-Roman", fontSize=11, leading=16, leftIndent=18, spaceAfter=3),
        "code": ParagraphStyle("code", parent=base["Code"], fontName="Courier", fontSize=9.2, leading=13, backColor=colors.HexColor("#f8fafc"), borderColor=colors.HexColor("#cbd5e1"), borderWidth=0.6, borderPadding=7, leftIndent=8, rightIndent=8, spaceAfter=8),
        "tbl": ParagraphStyle("tbl", parent=base["Normal"], fontName="Times-Roman", fontSize=9.5, leading=12.5),
        "tbl_hdr": ParagraphStyle("tbl_hdr", parent=base["Normal"], fontName="Times-Bold", fontSize=9.8, leading=13),
        "tbl_c": ParagraphStyle("tbl_c", parent=base["Normal"], fontName="Times-Roman", fontSize=9.8, leading=13, alignment=TA_CENTER),
        "tbl_cb": ParagraphStyle("tbl_cb", parent=base["Normal"], fontName="Times-Bold", fontSize=9.8, leading=13, alignment=TA_CENTER),
        "caption": ParagraphStyle("caption", parent=base["Normal"], fontName="Times-Italic", fontSize=9.5, leading=13, alignment=TA_CENTER, textColor=colors.HexColor("#475569"), spaceAfter=10),
    }


def _on_page(canvas_obj, _doc):
    pdf_page = canvas_obj.getPageNumber()
    display_num = pdf_page if pdf_page <= FRONT_MATTER_PAGES else (pdf_page - FRONT_MATTER_PAGES)
    canvas_obj.saveState()
    canvas_obj.setFont("Times-Roman", 10.5)
    canvas_obj.drawRightString(A4[0] - 0.55 * inch, 0.45 * inch, str(display_num))
    canvas_obj.restoreState()


def _make_table(data: list[list[Any]], col_widths: list[float], st: dict[str, ParagraphStyle], center_cols: set[int] | None = None, bold_rows: set[int] | None = None, compact: bool = False) -> Table:
    center_cols = center_cols or set()
    bold_rows = bold_rows or set()
    rows = []
    for r_idx, row in enumerate(data):
        cells = []
        for c_idx, val in enumerate(row):
            if r_idx == 0:
                style = st["tbl_cb"] if c_idx in center_cols else st["tbl_hdr"]
            elif r_idx in bold_rows:
                style = st["tbl_cb"] if c_idx in center_cols else st["tbl_hdr"]
            else:
                style = st["tbl_c"] if c_idx in center_cols else st["tbl"]
            cells.append(Paragraph(str(val), style))
        rows.append(cells)

    t = Table(rows, colWidths=col_widths, repeatRows=1)
    pad = 3.5 if compact else 5
    t.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.75, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), pad),
                ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return t


def _img(filename: str, width_in: float = 6.1) -> Image:
    path = os.path.join(ASSETS_DIR, filename)
    im = Image(path)
    ratio = im.imageHeight / im.imageWidth
    im.drawWidth = width_in * inch
    im.drawHeight = width_in * ratio * inch
    return im


def build_pdf_story(page_map: dict[str, int], st: dict[str, ParagraphStyle]) -> list[Any]:
    story: list[Any] = []

    # --- Page 1: Cover Page ---
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("A<br/><br/>MINI PROJECT REPORT<br/><br/>ON", st["cover_bold"]))
    story.append(Paragraph("“SpendWise”", st["cover_title"]))
    story.append(Paragraph("(Personal &amp; Hostel Expense &amp; Budget Tracker)", st["cover_bold"]))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph(
        "SUBMITTED<br/>TO<br/><br/>"
        "<b>SAVITRIBAI PHULE PUNE UNIVERSITY</b><br/>"
        "IN PARTIAL FULFILLMENT OF<br/>"
        "<b>MASTERS OF COMPUTER APPLICATION</b><br/>"
        "<b>(MCA)</b>",
        st["cover_norm"],
    ))
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("SUBMITTED BY<br/><br/><b>Prapti Pratap Sawant</b>", st["cover_bold"]))
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("UNDER THE GUIDANCE OF<br/><br/><b>Prof. Pravin Pawade</b>", st["cover_bold"]))
    story.append(Spacer(1, 0.55 * inch))
    story.append(Paragraph(
        "Akole Taluka Education Society’s<br/>"
        "<b>AGASTI INSTITUTE OF MANAGEMENT,<br/>"
        "COMPUTER APPLICATION AND RESEARCH (AIMCAR),<br/>"
        "AKOLE</b><br/>"
        "2026–2027",
        st["cover_bold"],
    ))
    story.append(PageBreak())

    # --- Page 2: Declaration ---
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("<u>DECLARATION</u>", st["front_title"]))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;I, hereby declare that, the <b>Mini Project Report</b> entitled "
        "<b>“SpendWise”</b> submitted for the award of the Degree of <font color='#1e3a8a'><b>Master In Computer Application</b></font> "
        "under the faculty <font color='#1e3a8a'><b>Commerce and Management of Savitribai Phule Pune University, Pune</b></font> "
        "is an outcome of my own efforts and a genuine research work done under the guidance of <b>Prof. Pravin Pawade</b>. "
        "I also declare that, this Mini Project Report or any part therein has not been previously submitted by me for the award of "
        "any Degree, Diploma, Associateship, Fellowship or Titles in this or any other University or any other Institution of Higher Learning.",
        st["body"],
    ))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph(
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;I, further declare that the material obtained from other sources has been duly acknowledged.",
        st["body"],
    ))
    story.append(Spacer(1, 1.8 * inch))
    story.append(Paragraph(
        "<b>Place : Akole &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; "
        "<font color='#92400e'>Name of student</font></b><br/>"
        "<b>Date : __ / __ / 2026 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Prapti Pratap Sawant</b>",
        st["body"],
    ))
    story.append(PageBreak())

    # --- Page 3: Acknowledgement ---
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("<u>ACKNOWLEDGEMENT</u>", st["front_title"]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph(
        "<i>This Mini project report is a fruitful outcome of experiences, challenges, and relationships involving many great people "
        "to whom I am more indebted than I can possibly acknowledge. Some of them, however, deserve special thanks. I take this "
        "opportunity with much pleasure to thank all, who directly and indirectly contributed, helped me for this Mini Project.</i>",
        st["italic_body"],
    ))
    story.append(Paragraph(
        "<i>I, take this opportunity to express my deep sense of gratitude and indebtedness to my research guide <b>Prof. Pravin Pawade</b> "
        "for his keen interest, dynamic guidance and constant encouragement.</i>",
        st["italic_body"],
    ))
    story.append(Paragraph(
        "<i>I, express deep sense of gratitude to <b>ATES’s Agasti Institute of Management, Computer Application and Research (AIMCAR), Akole</b> "
        "for continuous encouragement and support to complete this Mini Project Report.</i>",
        st["italic_body"],
    ))
    story.append(Paragraph(
        "<i>I, owe sincere thanks to <b>Mr. ___________________, Mr. ___________________, Mr. ___________________</b> and "
        "<b>Mr. ___________________</b> for their stimulating support to complete this Mini Project Report.</i>",
        st["italic_body"],
    ))
    story.append(Spacer(1, 1.4 * inch))
    story.append(Paragraph(
        "<b>Place : Akole &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; "
        "<font color='#92400e'>Name of student</font></b><br/>"
        "<b>Date : __ / __ / 2026 &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Prapti Pratap Sawant</b>",
        st["body"],
    ))
    story.append(PageBreak())

    # --- Page 4: INDEX ---
    story.append(Paragraph("INDEX", st["front_title"]))
    idx_rows = [["Chapter No.", "Details", "Page No."]]
    bold_idx = set()
    for i, (ch, det, key, is_main) in enumerate(INDEX_SPEC, start=1):
        pno = str(page_map.get(key, "-"))
        idx_rows.append([ch, det, pno])
        if is_main:
            bold_idx.add(i)
    story.append(_make_table(idx_rows, [0.95 * inch, 4.65 * inch, 0.85 * inch], st, center_cols={0, 2}, bold_rows=bold_idx, compact=True))
    story.append(PageBreak())

    # --- Chapter 1: Introduction ---
    story.append(SectionMarker("sec_1", page_map))
    story.append(Paragraph("1: Introduction", st["chapter"]))
    story.append(Paragraph(
        "Managing daily expenses is a common challenge for students living in hostels, paying guests, and households. "
        "Small daily UPI payments, mess fees, transport fares, and shared utility bills quickly add up, making it difficult to "
        "remember where monthly allowances were spent. Tracking expenses manually through paper diaries, payment screenshots, or "
        "basic spreadsheets is time-consuming and often fails to warn users before their budget is exhausted.",
        st["body"],
    ))
    story.append(Paragraph(
        "To solve this problem, the <b>SpendWise Expense &amp; Budget Tracker</b> is designed as a simple and user-friendly web "
        "application that helps users record their income and expenses digitally. By organizing transactions, setting monthly and "
        "category-level budget limits, tracking upcoming bill due dates, and generating downloadable PDF statements, SpendWise "
        "enables users to stay within budget and avoid missed payments.",
        st["body"],
    ))

    story.append(SectionMarker("sec_1_1", page_map))
    story.append(Paragraph("1.1 Abstract", st["h2"]))
    story.append(Paragraph(
        "SpendWise Expense &amp; Budget Tracker is a web-based application built to help students, hostel residents, and individuals "
        "record daily income and expense transactions and monitor budget usage in real time. The system stores details such as title, "
        "transaction type (expense or income), category, amount, payment mode, date, and optional notes.",
        st["body"],
    ))
    story.append(Paragraph(
        "The dashboard summarizes total income, total spent, remaining budget, and overall percentage utilization using color-coded "
        "status badges: <b>green</b> for safe (&lt; 75%), <b>yellow</b> for warning (75%–99%), and <b>red</b> for exceeded (&ge; 100%). "
        "Users can also configure category-wise budget caps, schedule upcoming bill reminders and mark them as paid, search and filter "
        "transactions, load sample demo records in one click, and export weekly or monthly PDF statements and CSV files. Each user "
        "registers and logs into an isolated personal ledger protected by hashed passwords.",
        st["body"],
    ))

    story.append(SectionMarker("sec_1_2", page_map))
    story.append(Paragraph("1.2 Existing System and Need for System", st["h2"]))
    story.append(Paragraph("<b>Existing system (common situation):</b>", st["h3"]))
    for idx, txt in enumerate([
        "Many students and individuals track expenses manually using paper notes, memory, or scattered UPI app histories.",
        "There is no automatic budget warning threshold, so overspending is noticed only after the allowance runs out.",
        "Manual spreadsheets require constant formatting and do not highlight upcoming hostel rent or utility due dates.",
        "Generating organized weekly or monthly expense summaries takes extra manual effort.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(Paragraph("<b>Need for this system:</b>", st["h3"]))
    for idx, txt in enumerate([
        "A centralized web ledger records all income and expense entries in one searchable place.",
        "Color-coded budget bars help users immediately identify categories approaching their spending limit.",
        "Scheduled bill reminders clearly show overdue and upcoming bills with days remaining.",
        "One-click PDF statements and CSV exports provide clean records for monthly review.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(SectionMarker("sec_1_3", page_map))
    story.append(Paragraph("1.3 Scope of System", st["h2"]))
    story.append(Paragraph("<b>This system can be used by:</b>", st["h3"]))
    for idx, txt in enumerate([
        "College and hostel students managing monthly allowances and mess/rent expenses",
        "Individuals and families tracking household budgets and utility bills",
        "Freelancers monitoring side-income alongside everyday spending",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(Paragraph("<b>In-scope features (implemented):</b>", st["h3"]))
    for idx, txt in enumerate([
        "User authentication (register / login / logout) with per-user data isolation",
        "Add, search, filter, and delete income and expense transactions",
        "Overall monthly budget and per-category budget caps with automatic color-coded progress",
        "Scheduled bill due reminders (overdue / due soon / upcoming) and Mark Paid workflow",
        "One-click Load Sample Data seeder for quick demonstration",
        "Weekly/Monthly PDF financial statement generation and CSV export",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(Paragraph("<b>Out of scope (not implemented in this code):</b>", st["h3"]))
    for idx, txt in enumerate([
        "Automatic SMS/bank API transaction import",
        "Automated email/SMS/push notifications for bills",
        "Multi-user split-expense settlement or cloud multi-device sync",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(SectionMarker("sec_1_4", page_map))
    story.append(Paragraph("1.4 Operating Environment – Hardware and Software", st["h2"]))
    story.append(Paragraph("<b>Hardware:</b>", st["h3"]))
    for idx, txt in enumerate([
        "Client side: Any PC, laptop, tablet, or smartphone with a modern web browser",
        "Server side: Any machine capable of running Python 3.x (2 GB+ RAM, 100 MB disk space)",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))
    story.append(Paragraph("<b>Software:</b>", st["h3"]))
    for idx, txt in enumerate([
        "Python 3.13 environment",
        "Flask web framework, Flask-Login, Werkzeug Security, ReportLab",
        "SQLite database file (<i>spendwise.db</i>) and modern web browser (Chrome, Edge, Firefox)",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(SectionMarker("sec_1_5", page_map))
    story.append(Paragraph("1.5 Brief Description of Technology Used", st["h2"]))
    for idx, txt in enumerate([
        "<b>Frontend (HTML5, CSS3, JavaScript):</b> Builds responsive dark-themed forms, tables, and dynamic category switching.",
        "<b>Flask:</b> Lightweight Python web framework handling backend routes, form validation, and Jinja2 templates.",
        "<b>Flask-Login:</b> Manages user login sessions and protects authenticated routes.",
        "<b>Werkzeug Security:</b> Provides PBKDF2 password hashing (<i>generate_password_hash</i>) and verification.",
        "<b>SQLite:</b> Embedded relational database storing users, transactions, category budgets, and bills in <i>spendwise.db</i>.",
        "<b>ReportLab:</b> Generates downloadable weekly and monthly PDF statements directly in memory.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))
    story.append(Paragraph("<b>1.5.1 Operating systems used:</b> Cross-platform on Windows, Linux, and macOS.", st["body"]))
    story.append(PageBreak())

    # --- Chapter 2: Proposed System ---
    story.append(SectionMarker("sec_2", page_map))
    story.append(Paragraph("2: Proposed System", st["chapter"]))

    story.append(SectionMarker("sec_2_1", page_map))
    story.append(Paragraph("2.1 Feasibility Study", st["h2"]))
    story.append(Paragraph("<b>Technical feasibility:</b>", st["h3"]))
    for idx, txt in enumerate([
        "Uses stable, mature open-source Python technologies: Flask, SQLite, and ReportLab.",
        "Runs effortlessly on a standard laptop with minimal CPU and memory overhead.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))
    story.append(Paragraph("<b>Economic feasibility:</b>", st["h3"]))
    for idx, txt in enumerate([
        "All frameworks and libraries are 100% open-source with zero licensing cost.",
        "No paid cloud database or external hosting subscription is required.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))
    story.append(Paragraph("<b>Operational feasibility:</b>", st["h3"]))
    for idx, txt in enumerate([
        "Minimal workflow: Register/Login → Add Entry / Load Sample Data → Monitor Budgets &amp; Bills → Export PDF.",
        "Clean visual badges (green/yellow/red) make budget status understandable without training.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(SectionMarker("sec_2_2", page_map))
    story.append(Paragraph("2.2 Objectives of Proposed System", st["h2"]))
    for idx, txt in enumerate([
        "To provide an organized digital ledger for daily expenses and income.",
        "To prevent overspending through real-time monthly and category budget utilization bars.",
        "To track hostel rent, mess, and utility due dates with urgency indicators.",
        "To enable fast filtering and search across past transactions.",
        "To generate downloadable weekly/monthly PDF statements and CSV files.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(SectionMarker("sec_2_3", page_map))
    story.append(Paragraph("2.3 Users of System", st["h2"]))
    for idx, txt in enumerate([
        "Hostel and college students managing monthly allowances",
        "Individuals and working professionals tracking personal budgets",
        "Households monitoring monthly utility bills and grocery expenses",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))
    story.append(PageBreak())

    # --- Chapter 3: Analysis and Design ---
    story.append(SectionMarker("sec_3", page_map))
    story.append(Paragraph("3: Analysis and Design", st["chapter"]))

    story.append(SectionMarker("sec_3_1", page_map))
    story.append(Paragraph("3.1 System Requirements", st["h2"]))
    story.append(Paragraph("<b>Functional Requirements:</b>", st["h3"]))
    for idx, txt in enumerate([
        "The system shall allow users to register an account with an initial monthly budget.",
        "The system shall allow users to log in and log out securely.",
        "The system shall allow users to add, search, filter, and delete expense/income transactions.",
        "The system shall calculate budget utilization percentage and classify it as Safe, Warning, or Exceeded.",
        "The system shall allow users to set category-wise spending limits.",
        "The system shall allow users to add bill reminders and mark bills as Paid.",
        "The system shall provide downloadable Weekly/Monthly PDF statements and CSV exports.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))

    story.append(Paragraph("<b>Non-Functional Requirements:</b>", st["h3"]))
    for idx, txt in enumerate([
        "<b>Security:</b> Passwords shall be stored using Werkzeug PBKDF2 hashing, never plain text.",
        "<b>Data Privacy:</b> Each user shall view and modify only their own records.",
        "<b>Usability:</b> Clean responsive interface with clear color-coded alerts.",
        "<b>Reliability:</b> All financial records persist in SQLite across restarts.",
        "<b>Maintainability:</b> Code separated cleanly into <i>db.py</i>, <i>utils.py</i>, <i>app.py</i>, and Jinja templates.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))
    story.append(PageBreak())

    story.append(SectionMarker("sec_3_2", page_map))
    story.append(Paragraph("3.2 Entity Relationship Diagram (ERD)", st["h2"]))
    story.append(Paragraph("<b>Relationship:</b> One user owns many transactions, category budgets, and bills (1 to Many).", st["body"]))
    story.append(_img("fig_erd.png", 6.1))
    story.append(Paragraph("Figure 3.1: Entity Relationship Diagram for SpendWise", st["caption"]))
    story.append(PageBreak())

    story.append(SectionMarker("sec_3_3", page_map))
    story.append(Paragraph("3.3 Table Design", st["h2"]))
    story.append(Paragraph("<b>1) Table: users</b> — Stores registered account credentials and monthly budget limit.", st["body"]))
    story.append(_make_table(
        [
            ["Field Name", "Data Type", "Constraints", "Description"],
            ["id", "INTEGER", "PRIMARY KEY, AUTOINCREMENT", "Unique user identifier"],
            ["username", "TEXT", "NOT NULL, UNIQUE", "Login username"],
            ["full_name", "TEXT", "NOT NULL, DEFAULT ''", "Display name of user"],
            ["monthly_budget", "REAL", "NOT NULL, DEFAULT 10000", "Overall monthly budget cap (Rs.)"],
            ["password_hash", "TEXT", "NOT NULL", "Werkzeug hashed password"],
            ["created_at", "TEXT", "NOT NULL", "Account creation ISO timestamp"],
        ],
        [1.2 * inch, 0.9 * inch, 1.95 * inch, 2.35 * inch],
        st,
        compact=True,
    ))
    story.append(Spacer(1, 0.14 * inch))
    story.append(Paragraph("<b>2) Table: transactions</b> — Stores expense and income ledger records.", st["body"]))
    story.append(_make_table(
        [
            ["Field Name", "Data Type", "Constraints", "Description"],
            ["id", "INTEGER", "PRIMARY KEY, AUTOINCREMENT", "Unique transaction identifier"],
            ["user_id", "INTEGER", "NOT NULL, FK -> users(id)", "Owner of transaction"],
            ["title", "TEXT", "NOT NULL", "Title (e.g., Hostel Mess Fee)"],
            ["tx_type", "TEXT", "NOT NULL, DEFAULT 'expense'", "'expense' or 'income'"],
            ["category", "TEXT", "NOT NULL", "Category (e.g., Food & Mess)"],
            ["amount", "REAL", "NOT NULL", "Positive transaction amount"],
            ["payment_mode", "TEXT", "NOT NULL, DEFAULT 'UPI'", "UPI / Cash / Card / Net Banking"],
            ["tx_date", "TEXT", "NOT NULL", "Transaction date (YYYY-MM-DD)"],
            ["notes", "TEXT", "DEFAULT ''", "Optional remarks"],
            ["created_at", "TEXT", "NOT NULL", "Record creation ISO timestamp"],
        ],
        [1.2 * inch, 0.9 * inch, 1.95 * inch, 2.35 * inch],
        st,
        compact=True,
    ))
    story.append(Spacer(1, 0.14 * inch))
    story.append(Paragraph("<b>3) Tables: category_budgets &amp; bills</b> — Store category limits and scheduled bill due dates.", st["body"]))
    story.append(_make_table(
        [
            ["Table", "Field Name", "Data Type", "Constraints", "Description"],
            ["category_budgets", "id", "INTEGER", "PK, AUTOINCREMENT", "Unique budget entry id"],
            ["category_budgets", "user_id, category", "INTEGER, TEXT", "FK -> users(id), UNIQUE pair", "Category name per user"],
            ["category_budgets", "limit_amount", "REAL", "NOT NULL", "Spending cap for category"],
            ["bills", "id, user_id", "INTEGER", "PK, FK -> users(id)", "Bill id and owner"],
            ["bills", "title, amount, due_date", "TEXT, REAL, TEXT", "NOT NULL", "Bill title, amount, due date"],
            ["bills", "status, paid_at", "TEXT", "DEFAULT 'pending', NULL", "'pending' or 'paid' & timestamp"],
        ],
        [1.2 * inch, 1.3 * inch, 0.9 * inch, 1.45 * inch, 1.55 * inch],
        st,
        compact=True,
    ))
    story.append(PageBreak())

    for key, heading, img_name, cap in [
        ("sec_3_4", "3.4 Use Case Diagram", "fig_usecase.png", "Figure 3.2: Use Case Diagram"),
        ("sec_3_5", "3.5 Class Diagram", "fig_class.png", "Figure 3.3: Class Diagram"),
        ("sec_3_6", "3.6 Activity Diagram", "fig_activity.png", "Figure 3.4: Activity Diagram"),
        ("sec_3_7", "3.7 Sequence Diagram", "fig_sequence.png", "Figure 3.5: System Sequence Diagram"),
    ]:
        story.append(SectionMarker(key, page_map))
        story.append(Paragraph(heading, st["h2"]))
        story.append(Spacer(1, 0.1 * inch))
        story.append(_img(img_name, 6.2))
        story.append(Paragraph(cap, st["caption"]))
        story.append(PageBreak())

    story.append(SectionMarker("sec_3_8", page_map))
    story.append(Paragraph("3.8 Deployment Diagram &amp; Module Hierarchy Diagram", st["h2"]))
    story.append(_img("fig_deployment.png", 6.0))
    story.append(Paragraph("Figure 3.6: Deployment Diagram", st["caption"]))
    story.append(_img("fig_module_hierarchy.png", 6.0))
    story.append(Paragraph("Figure 3.7: Module Hierarchy Diagram", st["caption"]))
    story.append(PageBreak())

    story.append(SectionMarker("sec_3_9", page_map))
    story.append(Paragraph("3.9 Sample Input and Output Screens", st["h2"]))
    story.append(_img("fig_screen_login.png", 5.8))
    story.append(Paragraph("Screen 1: Login Screen", st["caption"]))
    story.append(_img("fig_screen_add.png", 5.8))
    story.append(Paragraph("Screen 2: Add Transaction Input Screen (Valid Data)", st["caption"]))
    story.append(PageBreak())
    story.append(_img("fig_screen_dashboard.png", 6.0))
    story.append(Paragraph("Screen 3: Dashboard Output Screen (7 Valid Records)", st["caption"]))
    story.append(_img("fig_screen_bills_budgets.png", 6.0))
    story.append(Paragraph("Screen 4: Budgets &amp; Scheduled Bills Output Screen (6 Records)", st["caption"]))
    story.append(PageBreak())

    # --- Chapter 4: Coding ---
    story.append(SectionMarker("sec_4", page_map))
    story.append(Paragraph("4: Coding", st["chapter"]))

    story.append(SectionMarker("sec_4_1", page_map))
    story.append(Paragraph("4.1 Algorithms (High-Level)", st["h2"]))
    story.append(Paragraph("These core algorithms run in the Python/Flask backend (<i>utils.py</i> and <i>app.py</i>).", st["body"]))

    algos = [
        ("A) Budget Status Algorithm",
         "Classify overall or category spending into Safe, Warning, or Exceeded color indicators.",
         ["spent (float total expense)", "limit_amount (float budget cap)"],
         ["Read total spent and budget limit.", "If limit_amount &le; 0, return 0% safe (if spent &le; 0) else 100% exceeded.",
          "Compute pct = round((spent / limit_amount) * 100, 1).",
          "If pct &ge; 100 → Exceeded (Red); if pct &ge; 75 → Warning (Yellow); else Safe (Green)."],
         "pct (float), status_color ('safe' | 'warning' | 'exceeded')"),
        ("B) Login Algorithm (Authentication)",
         "Authenticate registered users and grant isolated session access.",
         ["username (string)", "password (string)"],
         ["Read username and password from POST /login.", "Query users table for matching username.",
          "Verify password against password_hash using Werkzeug check_password_hash().",
          "If valid, create Flask-Login session via login_user() and redirect to /dashboard; else show error flash."],
         "Authenticated session redirect or 401 error flash"),
        ("C) Bill Urgency &amp; Alert Algorithm",
         "Highlight pending bills that are overdue or due within 3 days.",
         ["due_date (YYYY-MM-DD string)", "status ('pending' | 'paid')"],
         ["Convert due_date into date object and compute dleft = (due - today).days.",
          "If status == 'paid', return Safe (Green).",
          "If dleft &lt; 0 → Overdue (Red); if dleft &le; 3 → Due Soon (Yellow); else Safe (Green)."],
         "days_left (int), urgency ('safe' | 'warning' | 'exceeded')"),
        ("D) PDF Statement Generation Algorithm",
         "Export weekly or monthly transaction ledgers as a downloadable PDF.",
         ["user_id", "period ('weekly' | 'monthly')"],
         ["Fetch user transactions within 7-day (weekly) or 30-day (monthly) window.",
          "Compute total income, total expense, and budget percentage via summarize_transactions().",
          "Initialize ReportLab Canvas on an in-memory io.BytesIO buffer and render tabular rows with automatic pagination.",
          "Return PDF stream via Flask send_file() as an attachment."],
         "Downloadable PDF file (spendwise_weekly_statement.pdf / spendwise_monthly_statement.pdf)"),
    ]
    for title, goal, inputs, steps, out in algos:
        story.append(Paragraph(f"<b>{title}</b>", st["h3"]))
        story.append(Paragraph(f"<b>Goal:</b> {goal}", st["body"]))
        story.append(Paragraph("<b>Inputs:</b> " + "; ".join(inputs), st["body"]))
        for idx, s in enumerate(steps, 1):
            story.append(Paragraph(f"{idx}. {s}", st["bullet"]))
        story.append(Paragraph(f"<b>Output:</b> {out}", st["body"]))

    story.append(PageBreak())
    story.append(SectionMarker("sec_4_2", page_map))
    story.append(Paragraph("4.2 Code Snippets (Key Parts)", st["h2"]))

    story.append(KeepTogether([
        Paragraph("<b>1) Budget Utilization &amp; Bill Urgency (utils.py)</b>", st["h3"]),
        Paragraph(
            "def budget_status(spent: float, limit_amount: float) -> tuple[float, str]:<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;if limit_amount &lt;= 0:<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;return (0.0, 'safe') if spent &lt;= 0 else (100.0, 'exceeded')<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;pct = round((spent / limit_amount) * 100, 1)<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;if pct &gt;= 100: return pct, 'exceeded'<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;if pct &gt;= 75: return pct, 'warning'<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;return pct, 'safe'<br/><br/>"
            "def bill_urgency(due_date_str: str, status: str) -> tuple[int, str]:<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;due = datetime.strptime(due_date_str, '%Y-%m-%d').date()<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;dleft = (due - date.today()).days<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;if status == 'paid': return dleft, 'safe'<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;if dleft &lt; 0: return dleft, 'exceeded'<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;if dleft &lt;= 3: return dleft, 'warning'<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;return dleft, 'safe'",
            st["code"],
        ),
    ]))

    story.append(KeepTogether([
        Paragraph("<b>2) Password Hashing &amp; Verification (app.py)</b>", st["h3"]),
        Paragraph(
            "password_hash = generate_password_hash(password)<br/>"
            "if row and check_password_hash(row['password_hash'], password):<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;login_user(user)",
            st["code"],
        ),
    ]))

    story.append(KeepTogether([
        Paragraph("<b>3) Transaction Aggregation Summary (utils.py)</b>", st["h3"]),
        Paragraph(
            "def summarize_transactions(transactions: list[dict[str, Any]]) -> dict[str, Any]:<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;total_income = sum(t['amount'] for t in transactions if t['tx_type'] == 'income')<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;total_expense = sum(t['amount'] for t in transactions if t['tx_type'] == 'expense')<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;by_category = defaultdict(float)<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;for t in transactions:<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;if t['tx_type'] == 'expense': by_category[t['category']] += t['amount']<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;return {'total_income': round(total_income, 2), 'total_expense': round(total_expense, 2),<br/>"
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'net_balance': round(total_income - total_expense, 2)}",
            st["code"],
        ),
    ]))
    story.append(PageBreak())

    # --- Chapter 5: Testing ---
    story.append(SectionMarker("sec_5", page_map))
    story.append(Paragraph("5: Testing", st["chapter"]))

    story.append(SectionMarker("sec_5_1", page_map))
    story.append(Paragraph("5.1 Test Strategy", st["h2"]))
    for title, pts in [
        ("1. Functional Testing", ["Verify register, login, logout, dashboard, add/delete transaction, budgets, bills, and PDF/CSV routes."]),
        ("2. Validation Testing", ["Test empty title/category, negative amounts, and invalid YYYY-MM-DD dates (HTTP 400)."]),
        ("3. Security Testing", ["Verify Werkzeug password hashing in SQLite and confirm strict per-user data isolation."]),
        ("4. UI Testing", ["Confirm Safe/Warning/Exceeded badge colors, navigation links, and mobile responsiveness."]),
        ("5. Report Testing", ["Confirm Weekly/Monthly PDFs start with %PDF and CSV exports contain valid header and ledger rows."]),
    ]:
        story.append(Paragraph(f"<b>{title}</b>", st["h3"]))
        for p in pts:
            story.append(Paragraph(f"• {p}", st["bullet"]))

    story.append(SectionMarker("sec_5_2", page_map))
    story.append(Paragraph("5.2 Unit Test Plan", st["h2"]))
    for p in [
        "<i>budget_status()</i>: 5000/10000 → (50.0, 'safe'); 7500/10000 → (75.0, 'warning'); 10000/10000 → (100.0, 'exceeded').",
        "<i>bill_urgency()</i>: past due pending → 'exceeded'; due in 2 days → 'warning'; due in 7 days or paid → 'safe'.",
        "<i>summarize_transactions()</i>: verifies total_income, total_expense, net_balance, and descending category sort.",
    ]:
        story.append(Paragraph(f"• {p}", st["bullet"]))

    story.append(SectionMarker("sec_5_3", page_map))
    story.append(Paragraph("5.3 Acceptance Test Plan", st["h2"]))
    story.append(Paragraph(
        "The system is accepted when all 6 automated pytest suites (<i>tests/test_app.py</i>) pass with 0 failures, verifying auth, "
        "CRUD, validation, user isolation, budget bars, bill marking, and PDF/CSV generation.",
        st["body"],
    ))

    story.append(SectionMarker("sec_5_4", page_map))
    story.append(Paragraph("5.4 Test Cases / Test Script (Expanded)", st["h2"]))
    story.append(_make_table(
        [
            ["Test Case", "Steps", "Expected Result", "Result"],
            ["TC01 Register", "Open /register, enter details & submit", "Account created, redirected to /login", "Pass"],
            ["TC02 Login Valid", "Open /login, enter valid credentials", "Redirected to /dashboard", "Pass"],
            ["TC03 Login Invalid", "Enter wrong password on /login", "'Invalid username or password' shown", "Pass"],
            ["TC04 Validation", "Submit negative amount or empty title", "HTTP 400 validation message shown", "Pass"],
            ["TC05 Load Demo", "Click 'Load Sample Data' on dashboard", "8 transactions, 3 budgets &amp; 3 bills added", "Pass"],
            ["TC06 Filter/Search", "Filter type=expense &amp; query=Mess", "Only matching expenses displayed", "Pass"],
            ["TC07 Budget Cap", "Set category limit via /budgets", "Progress bar updates with color badge", "Pass"],
            ["TC08 Mark Bill Paid", "Click 'Mark Paid' on pending bill", "Bill status changes to Paid (green)", "Pass"],
            ["TC09 Delete Entry", "Click Delete on a transaction", "Transaction removed from SQLite", "Pass"],
            ["TC10 Weekly PDF", "Click Weekly PDF statement link", "Valid %PDF file downloads", "Pass"],
            ["TC11 Monthly PDF", "Click Monthly PDF statement link", "Valid %PDF file downloads", "Pass"],
            ["TC12 User Isolation", "User B attempts to delete User A record", "HTTP 404; User A data remains private", "Pass"],
        ],
        [1.3 * inch, 2.25 * inch, 2.2 * inch, 0.65 * inch],
        st,
        center_cols={3},
        compact=True,
    ))
    story.append(PageBreak())

    # --- Chapters 6, 7, 8, 9 ---
    story.append(SectionMarker("sec_6", page_map))
    story.append(Paragraph("6: Limitations of Proposed System", st["chapter"]))
    for idx, txt in enumerate([
        "Transactions are entered manually or via demo seed; automatic bank SMS/UPI parsing is not included.",
        "No automated email, SMS, or push notifications for upcoming bill due dates.",
        "SQLite is ideal for single-user or small deployments rather than large high-concurrency clusters.",
        "No password reset via email or multi-user shared expense splitting.",
        "PDF statements present tabular summaries without embedded graphical charts.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))
    story.append(Spacer(1, 0.25 * inch))

    story.append(SectionMarker("sec_7", page_map))
    story.append(Paragraph("7: Proposed Enhancements", st["chapter"]))
    for idx, txt in enumerate([
        "Add interactive monthly spending trend charts using Chart.js.",
        "Implement roommate/group expense splitting for shared hostel accommodations.",
        "Add automated email (SMTP) reminders for overdue bills.",
        "Support recurring auto-logged monthly rent and subscription entries.",
        "Deploy to cloud hosting using Gunicorn, Nginx, or Docker.",
    ], 1):
        story.append(Paragraph(f"{idx}) {txt}", st["bullet"]))
    story.append(PageBreak())

    story.append(SectionMarker("sec_8", page_map))
    story.append(Paragraph("8: Conclusion", st["chapter"]))
    story.append(Paragraph(
        "SpendWise — Personal &amp; Hostel Expense &amp; Budget Tracker offers a practical, secure, and user-friendly web platform "
        "for recording daily expenses and allowances. Through color-coded budget status badges, category spending limits, bill due-date "
        "reminders, and one-click PDF/CSV statement exports, the system empowers students and households to monitor spending habits "
        "effectively and avoid end-of-month financial shortages.",
        st["body"],
    ))
    story.append(Spacer(1, 0.3 * inch))

    story.append(SectionMarker("sec_9", page_map))
    story.append(Paragraph("9: Bibliography", st["chapter"]))
    for idx, ref in enumerate([
        "Flask Documentation: https://flask.palletsprojects.com/",
        "Flask-Login Documentation: https://flask-login.readthedocs.io/",
        "Werkzeug Documentation: https://werkzeug.palletsprojects.com/",
        "SQLite Documentation: https://www.sqlite.org/docs.html",
        "ReportLab Documentation: https://docs.reportlab.com/",
        "Pytest Documentation: https://docs.pytest.org/",
    ], 1):
        story.append(Paragraph(f"{idx}. {ref}", st["bullet"]))

    return story


def generate_pdf() -> dict[str, int]:
    st = _styles()
    page_map: dict[str, int] = {}

    doc1 = SimpleDocTemplate(
        PDF_OUT,
        pagesize=A4,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.7 * inch,
    )
    doc1.build(build_pdf_story(page_map, st), onFirstPage=_on_page, onLaterPages=_on_page)

    final_map = dict(page_map)
    doc2 = SimpleDocTemplate(
        PDF_OUT,
        pagesize=A4,
        leftMargin=0.8 * inch,
        rightMargin=0.8 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.7 * inch,
    )
    doc2.build(build_pdf_story(final_map, st), onFirstPage=_on_page, onLaterPages=_on_page)
    return final_map


def generate_docx(page_map: dict[str, int]) -> None:
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(11.5)

    def add_center(text: str, size: int = 12, bold: bool = False, red: bool = False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.size = Pt(size)
        r.bold = bold
        if red:
            r.font.color.rgb = RGBColor(0xDC, 0x26, 0x26)
        return p

    # Cover Page
    add_center("A\nMINI PROJECT REPORT\nON", 12, True)
    add_center("“SpendWise”", 20, True, red=True)
    add_center("(Personal & Hostel Expense & Budget Tracker)", 12, True)
    add_center("SUBMITTED TO\nSAVITRIBAI PHULE PUNE UNIVERSITY\nIN PARTIAL FULFILLMENT OF\nMASTERS OF COMPUTER APPLICATION (MCA)", 12, True)
    add_center("SUBMITTED BY\nPrapti Pratap Sawant", 12, True)
    add_center("UNDER THE GUIDANCE OF\nProf. Pravin Pawade", 12, True)
    add_center("Akole Taluka Education Society’s\nAGASTI INSTITUTE OF MANAGEMENT, COMPUTER APPLICATION AND RESEARCH (AIMCAR), AKOLE\n2026–2027", 11, True)
    doc.add_page_break()

    # Declaration & Acknowledgement
    doc.add_heading("DECLARATION", level=1)
    doc.add_paragraph(
        "I, hereby declare that, the Mini Project Report entitled “SpendWise” submitted for the award of the Degree of "
        "Master In Computer Application under the faculty Commerce and Management of Savitribai Phule Pune University, Pune "
        "is an outcome of my own efforts and a genuine research work done under the guidance of Prof. Pravin Pawade."
    )
    doc.add_paragraph("Place : Akole\t\t\tName of student: Prapti Pratap Sawant\nDate : __ / __ / 2026")
    doc.add_page_break()

    doc.add_heading("ACKNOWLEDGEMENT", level=1)
    doc.add_paragraph(
        "I take this opportunity to express my deep sense of gratitude to Prof. Pravin Pawade for his dynamic guidance and "
        "encouragement, and to ATES’s AIMCAR, Akole for continuous support to complete this Mini Project Report."
    )
    doc.add_paragraph("Place : Akole\t\t\tName of student: Prapti Pratap Sawant\nDate : __ / __ / 2026")
    doc.add_page_break()

    # INDEX
    add_center("INDEX", 15, True)
    tbl = doc.add_table(rows=1, cols=3)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tbl.rows[0].cells
    hdr[0].text, hdr[1].text, hdr[2].text = "Chapter No.", "Details", "Page No."
    for ch, det, key, is_main in INDEX_SPEC:
        row_cells = tbl.add_row().cells
        row_cells[0].text = ch
        row_cells[1].text = det
        row_cells[2].text = str(page_map.get(key, "-"))
        if is_main:
            for c in row_cells:
                for p in c.paragraphs:
                    for r in p.runs:
                        r.bold = True
    doc.add_page_break()

    # Chapters 1 - 9
    doc.add_heading("1: Introduction", level=1)
    doc.add_paragraph("SpendWise is a web-based personal and hostel expense and budget management system built with Python, Flask, and SQLite.")
    doc.add_heading("1.1 Abstract", level=2)
    doc.add_paragraph("Tracks income/expenses, monthly and category budget thresholds (Safe/Warning/Exceeded), scheduled bill alerts, and PDF/CSV exports.")
    doc.add_heading("1.2 Existing System and Need for System", level=2)
    doc.add_paragraph("Replaces manual paper notes and scattered UPI histories with centralized budget tracking and automated statements.")
    doc.add_heading("1.3 Scope of System", level=2)
    doc.add_paragraph("In-scope: Auth, transaction CRUD/filter, budgets, bills, demo seeder, PDF/CSV export.")
    doc.add_heading("1.4 Operating Environment – Hardware and Software", level=2)
    doc.add_paragraph("Python 3.13, Flask 3.1, Flask-Login, Werkzeug Security, SQLite (spendwise.db), ReportLab, modern browser.")
    doc.add_heading("1.5 Brief Description of Technology Used", level=2)
    doc.add_paragraph("Frontend: HTML5, CSS3, JavaScript | Backend: Python, Flask, Flask-Login, Werkzeug, ReportLab | Database: SQLite.")

    doc.add_heading("2: Proposed System", level=1)
    doc.add_heading("2.1 Feasibility Study", level=2)
    doc.add_paragraph("Technical, Economic, and Operational feasibility confirmed using open-source Python stack.")
    doc.add_heading("2.2 Objectives & 2.3 Users of System", level=2)
    doc.add_paragraph("Targeted for hostel students, individuals, and households to manage allowances and bills.")

    doc.add_heading("3: Analysis and Design", level=1)
    doc.add_heading("3.1 System Requirements", level=2)
    doc.add_paragraph("Functional and Non-Functional requirements covering auth, transactions, budgets, bills, hashing, and user isolation.")
    for title, fname in [
        ("3.2 Entity Relationship Diagram (ERD)", "fig_erd.png"),
        ("3.4 Use Case Diagram", "fig_usecase.png"),
        ("3.5 Class Diagram", "fig_class.png"),
        ("3.6 Activity Diagram", "fig_activity.png"),
        ("3.7 Sequence Diagram", "fig_sequence.png"),
        ("3.8 Deployment Diagram", "fig_deployment.png"),
        ("3.8 Module Hierarchy Diagram", "fig_module_hierarchy.png"),
        ("3.9 Sample Input Screen - Login", "fig_screen_login.png"),
        ("3.9 Sample Input Screen - Add Transaction", "fig_screen_add.png"),
        ("3.9 Sample Output Screen - Dashboard", "fig_screen_dashboard.png"),
        ("3.9 Sample Output Screen - Budgets & Bills", "fig_screen_bills_budgets.png"),
    ]:
        doc.add_heading(title, level=2)
        doc.add_picture(os.path.join(ASSETS_DIR, fname), width=Inches(5.8))

    doc.add_heading("4: Coding", level=1)
    doc.add_paragraph("Includes algorithms for Budget Status, Login, Bill Urgency, and PDF Statement Generation, plus Python snippets from utils.py and app.py.")
    doc.add_heading("5: Testing", level=1)
    doc.add_paragraph("All 6 pytest suites (TC01–TC12) passed with 0 failures.")
    doc.add_heading("6: Limitations of Proposed System", level=1)
    doc.add_paragraph("Manual entry (no bank SMS parsing), no automated email reminders, single-node SQLite.")
    doc.add_heading("7: Proposed Enhancements", level=1)
    doc.add_paragraph("Interactive charts, roommate expense splitting, SMTP reminders, cloud deployment.")
    doc.add_heading("8: Conclusion", level=1)
    doc.add_paragraph("SpendWise delivers an effective, lightweight expense and budget manager for students and households.")
    doc.add_heading("9: Bibliography", level=1)
    doc.add_paragraph("Flask, Flask-Login, Werkzeug, SQLite, ReportLab, Pytest official documentation.")

    doc.save(DOCX_OUT)


if __name__ == "__main__":
    pages = generate_pdf()
    generate_docx(pages)
    print("PDF written:", PDF_OUT)
    print("DOCX written:", DOCX_OUT)
    print("Body page map:", pages)
