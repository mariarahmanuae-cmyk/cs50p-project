# FinSight CLI: Personal Finance & Expense Analyzer
#### Description:

FinSight CLI is a command-line personal finance and expense analytics tool built in Python. Designed to transform raw bank statement CSV exports into actionable financial insights, the application automates transaction classification, tracks monthly cash flow, detects budget overruns, and renders a structured terminal dashboard alongside exportable CSV summary reports.

### Motivation & Problem Statement
Most personal budgeting workflows either require sharing sensitive banking credentials with third-party cloud apps or manually sorting hundreds of spreadsheet rows every month. FinSight CLI solves this locally with zero external cloud dependencies: users drop a standard bank CSV export into the workspace and immediately receive a category-by-category breakdown of spending efficiency, net savings rate, and threshold alerts.

### Architecture & File Breakdown
- **`project.py`**: The core entry point and analytics engine. It uses Python's `argparse` module to expose CLI flags for custom input statements, monthly filtering (`--month YYYY-MM`), configurable budget profiles (`--budgets`), and CSV report exporting (`--export`).
  - `categorize_transaction(description)`: Implements a case-insensitive regular expression rule engine (`CATEGORY_PATTERNS`) that maps noisy merchant strings (e.g., `"CARREFOUR HYPERMARKET ABU DHABI"`, `"ADNOC SERVICE STATION"`) into standardized spending categories.
  - `parse_transactions(filepath, month_filter)`: Validates CSV schemas, handles UTF-8 BOM encodings common in bank exports, sanitizes formatted currency strings, and separates inflows (`Income`) from outflows (`Expense`).
  - `analyze_budgets(transactions, budgets)`: Aggregates category totals, calculates net savings and savings rate percentages, and classifies each budget bucket into `OK`, `WARNING` (≥ 85% utilization), or `OVERRUN` (> 100% utilization).
  - `export_monthly_report(report, output_path)`: Serializes the analyzed breakdown into a clean, machine-readable CSV report for long-term archival or spreadsheet graphing.
  - `render_dashboard(...)`: Uses the `rich` library to display color-coded summary panels and alignment-safe tables in the terminal.
- **`test_project.py`**: An automated `pytest` test suite verifying regex classification accuracy, date filtering, error handling for malformed CSVs, budget variance math, and file export integrity using isolated `tmp_path` fixtures.
- **`budgets.json`**: A persistent JSON configuration file storing monthly spending caps per category. If deleted or omitted, the program automatically initializes sensible defaults on first run.
- **`sample_bank.csv`**: A realistic sample dataset containing multi-category expenses and income entries used for demonstration and verification.
- **`requirements.txt`**: Lists external dependencies (`rich` and `pytest`) so the environment can be reproduced cleanly via `pip install -r requirements.txt`.

### Design Decisions & Trade-Offs
1. **Regex Rule Engine vs. Exact String Matching**: Bank descriptors vary wildly across branches and payment processors. Using compiled regular expressions instead of exact substring checks allows a single concise pattern to capture dozens of merchant variations reliably.
2. **Separation of Pure Logic and Terminal I/O**: Rather than printing directly inside parsing or calculation functions, `parse_transactions` and `analyze_budgets` return structured Python dictionaries and lists. This separation made unit testing deterministic without needing to mock standard output.
3. **JSON for Budget Configuration**: Storing budget limits in `budgets.json` rather than hardcoding them inside `project.py` allows non-technical users to adjust their monthly limits without modifying source code.
