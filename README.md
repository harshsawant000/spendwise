# SpendWise — Personal & Hostel Expense & Budget Tracker

A full-stack **Python + Flask + SQLite** web application designed for college/hostel students, individuals, and households to record daily expenses and income, monitor monthly and category-level budget thresholds, track upcoming bill due dates, and export **Weekly/Monthly PDF financial statements** and **CSV** files.

This repository also includes the complete **SPPU MCA Mini Project Report** (`SpendWise_Mini_Project_Report.pdf` and `SpendWise_Mini_Project_Report.docx`), UML/deployment diagrams, UI screenshots, and automated `pytest` verification suite.

---

## Table of Contents
1. [Key Features](#key-features)
2. [Technology Stack](#technology-stack)
3. [Project Folder Structure](#project-folder-structure)
4. [Database Schema (`spendwise.db`)](#database-schema-spendwisedb)
5. [Prerequisites](#prerequisites)
6. [How to Run on Any System (Step-by-Step)](#how-to-run-on-any-system-step-by-step)
   - [Option A: Windows (PowerShell)](#option-a-windows-powershell)
   - [Option B: Windows (Command Prompt / CMD)](#option-b-windows-command-prompt--cmd)
   - [Option C: macOS & Linux (Bash / Zsh)](#option-c-macos--linux-bash--zsh)
7. [Using the Application](#using-the-application)
8. [Running Automated Tests](#running-automated-tests)
9. [Regenerating Project Reports & Diagrams](#regenerating-project-reports--diagrams)
10. [Troubleshooting](#troubleshooting)

---

## Key Features
- **User Authentication & Isolation:** Register, login, and logout powered by `Flask-Login` and `Werkzeug` PBKDF2 password hashing. Each user sees and manages only their own transactions, budgets, and bills.
- **Interactive Financial Dashboard:** Displays **Total Income**, **Total Spent**, **Budget Remaining**, and **Budget Used %** with color-coded status badges:
  - **Green (`Safe`)**: `< 75%` of budget used
  - **Yellow (`Warning`)**: `75% – 99%` of budget used
  - **Red (`Exceeded`)**: `>= 100%` of budget used
- **Transaction Management (`/transactions` & `/transactions/add`):**
  - Record `Expense` or `Income` entries with title, category, amount, payment mode (`UPI`, `Cash`, `Debit Card`, `Credit Card`, `Net Banking`), date (`YYYY-MM-DD`), and optional notes.
  - Search by title/notes and filter by transaction type or category.
  - Server-side validation rejects empty required fields, invalid dates, and non-positive amounts (`<= 0`).
- **Overall & Category Budgets (`/budgets`):** Set an overall monthly spending cap plus unique per-category limits with visual progress bars.
- **Bill Due-Date Reminders (`/bills`):** Track scheduled hostel, rent, mess, and utility bills (`Overdue` red, `Due <= 3 days` yellow, `Upcoming / Paid` green) and mark bills as paid.
- **One-Click Demo Data Seeder (`Load Sample Data`):** Instantly populates 8 realistic transactions, 3 category budgets, and 3 scheduled bills for testing or presentations.
- **PDF Statement & CSV Export (`/report.pdf`, `/export.csv`):** Download formatted **Weekly** (`7 days`) or **Monthly** (`30 days`) PDF statements via `ReportLab`, or export the full ledger as CSV.

---

## Technology Stack
| Layer | Technology |
|---|---|
| **Frontend** | HTML5, CSS3 (Responsive Dark Theme), Vanilla JavaScript, Jinja2 Templates |
| **Backend** | Python 3.10+, Flask 3.1.0, Flask-Login 0.6.3, Werkzeug 3.1.3 |
| **Database** | SQLite (`spendwise.db`) with Foreign Key enforcement |
| **PDF & Docs** | ReportLab 4.2.5, python-docx 1.1.2, Matplotlib 3.10.0, Pillow 11.1.0 |
| **Testing** | Pytest 8.3.4 |

---

## Project Folder Structure
```text
spendwise/
├── app.py                               # Flask application factory, routes & auth logic
├── db.py                                # SQLite connection, schema init & User model
├── utils.py                             # Budget/bill metrics, CSV & ReportLab PDF builders
├── requirements.txt                     # Python package dependencies
├── .gitignore                           # Excludes venv, caches, and local *.db files
├── README.md                            # Complete project & setup documentation
├── SpendWise_Mini_Project_Report.pdf    # Final formatted Mini Project Report (PDF)
├── SpendWise_Mini_Project_Report.docx   # Editable Mini Project Report (Word)
├── static/
│   └── css/
│       └── style.css                    # Responsive dark UI styles
├── templates/
│   ├── base.html                        # Shared navbar & flash message layout
│   ├── login.html                       # User login page
│   ├── register.html                    # User registration + initial budget setup
│   ├── dashboard.html                   # KPI cards, category bars & recent ledger
│   ├── add_transaction.html             # Expense/Income entry form
│   ├── transactions.html                # Full searchable/filterable ledger
│   ├── budgets.html                     # Monthly & category budget management
│   └── bills.html                       # Bill due-date reminders & Mark Paid
├── tests/
│   └── test_app.py                      # Unit, integration, security & export tests
└── docs/
    ├── generate_assets.py               # Generates UML diagrams & UI screen previews
    ├── generate_report.py               # Generates PDF & DOCX project reports
    └── assets/                          # Generated PNG diagrams & screen figures
```

---

## Database Schema (`spendwise.db`)
The SQLite database is created automatically on first run (`init_db()` in `db.py`) with four tables:
1. **`users`** — `id`, `username` (UNIQUE), `full_name`, `monthly_budget`, `password_hash`, `created_at`
2. **`transactions`** — `id`, `user_id` (FK → `users.id`), `title`, `tx_type`, `category`, `amount`, `payment_mode`, `tx_date`, `notes`, `created_at`
3. **`category_budgets`** — `id`, `user_id` (FK → `users.id`), `category`, `limit_amount`, `created_at`
4. **`bills`** — `id`, `user_id` (FK → `users.id`), `title`, `amount`, `due_date`, `status`, `paid_at`, `created_at`

---

## Prerequisites
- **Python 3.10 or higher** (tested on Python 3.13.1) — download from [python.org](https://www.python.org/downloads/)
  - *Windows tip:* During Python installation, check **"Add python.exe to PATH"**.
- **Git** — download from [git-scm.com](https://git-scm.com/downloads) (or download the repository ZIP from GitHub).
- A modern web browser (**Chrome**, **Edge**, or **Firefox**).

---

## How to Run on Any System (Step-by-Step)

### Option A: Windows (PowerShell)
1. **Clone the repository and enter the folder:**
   ```powershell
   git clone https://github.com/harshsawant000/spendwise.git
   cd spendwise
   ```
2. **Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\Activate.ps1
   ```
   *(You should now see `(venv)` at the beginning of your prompt.)*
3. **Install dependencies:**
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. **Start the application:**
   ```powershell
   python app.py
   ```
5. **Open in your browser:**
   Visit **[http://127.0.0.1:5050](http://127.0.0.1:5050)**

---

### Option B: Windows (Command Prompt / CMD)
```cmd
git clone https://github.com/harshsawant000/spendwise.git
cd spendwise
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
python app.py
```
Then open **[http://127.0.0.1:5050](http://127.0.0.1:5050)** in your browser.

---

### Option C: macOS & Linux (Bash / Zsh)
1. **Clone the repository and enter the folder:**
   ```bash
   git clone https://github.com/harshsawant000/spendwise.git
   cd spendwise
   ```
2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   *(On Ubuntu/Debian, if `venv` fails, install it first with `sudo apt install python3-venv`.)*
3. **Install dependencies:**
   ```bash
   python3 -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. **Start the application:**
   ```bash
   python3 app.py
   ```
5. **Open in your browser:**
   Visit **[http://127.0.0.1:5050](http://127.0.0.1:5050)**

---

## Using the Application
1. Click **Register** on the login page to create a new account and set your monthly budget (e.g., `10000`).
2. Log in with your username and password.
3. On the **Dashboard**, click **Load Sample Data** to populate 8 sample transactions, 3 category budgets, and 3 bills immediately—or click **+ Add Entry** to add your own transactions.
4. Use **Transactions** to search/filter entries, **Budgets** to adjust limits, **Bills** to track due dates and mark bills paid, and **PDF Statement** / **CSV** in the navbar to download reports.

---

## Running Automated Tests
With your virtual environment activated, run:
```bash
pytest -v
```
This runs all 6 test suites in `tests/test_app.py` covering:
- `budget_status()` thresholds (`safe`, `warning`, `exceeded`)
- `bill_urgency()` states (`exceeded`, `warning`, `safe`)
- `summarize_transactions()` totals and category sorting
- Authentication, PBKDF2 password hashing, and login error handling
- Form validation, demo seeding, filtering, category budgets, bill payment, PDF & CSV exports
- Per-user data isolation

---

## Regenerating Project Reports & Diagrams
If you modify the report content or diagrams in `docs/generate_report.py` or `docs/generate_assets.py`, regenerate `SpendWise_Mini_Project_Report.pdf` and `SpendWise_Mini_Project_Report.docx` with:
```bash
python docs/generate_assets.py
python docs/generate_report.py
```

---

## Troubleshooting
- **`python` is not recognized (Windows):** Reinstall Python with *"Add python.exe to PATH"* checked, or replace `python` with `py`.
- **PowerShell blocks `Activate.ps1`:** Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` before activating.
- **Port `5050` is already in use:** Run with a different port using Flask CLI:
  ```bash
  flask --app app run --host 127.0.0.1 --port 5051
  ```
- **Reset database:** Stop the server, delete `spendwise.db`, and restart `python app.py` to start with a clean database.
