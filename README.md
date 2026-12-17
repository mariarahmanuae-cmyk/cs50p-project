# 🌸 FinSight — Personal Finance & Budget Analyzer

FinSight is a personal finance and budget analyzer designed to help you track income, categorize expenses, manage monthly budgets, monitor savings, and generate reports.

**Live App:** [finsight-maria.streamlit.app](https://finsight-maria.streamlit.app/)

---

## Features

- **CSV Transaction Parsing:** Upload bank statement CSV files to automatically read and analyze transactions.
- **Automated Categorization:** Groups expenses into spending categories using rule-based matching.
- **Monthly Budget Tracking:** Set and adjust category budget caps and monitor spending utilization.
- **Financial Summary & KPIs:** Calculates total income, total expenses, net savings, and budget health at a glance.
- **Interactive Dashboard:** Visualize spending vs. budget with charts and interactive controls via Streamlit.
- **Exportable Reports:** Download summarized monthly reports directly as CSV files.
- **Automated Testing:** Core logic verified with `pytest` unit tests.

---

## Development Roadmap (Versions 1–4)

| Version | Milestone | Status & Highlights |
| :--- | :--- | :--- |
| **v1.0** | **Python CLI Finance Analyzer** | **Completed** (`project.py`, `test_project.py`). Command-line tool that parses CSV statements, initializes `budgets.json`, calculates totals/savings, and passes `pytest` unit tests. |
| **v2.0** | **Streamlit Interactive Dashboard** | **Live** (`app.py`). Adds browser-based CSV uploads, live sidebar budget inputs, KPI metric cards, spending-vs.-budget charts, and downloadable CSV reports. |
| **v3.0** | **Improved Categorization & Data Validation** | **Planned.** Multi-bank CSV column auto-mapping (separate `Debit`/`Credit` columns and varied date formats), custom keyword rules, duplicate transaction detection, and schema validation alerts. |
| **v4.0** | **Advanced Financial Analytics** | **Planned.** Multi-month trend comparisons, recurring subscription detection, spending anomaly alerts, and savings projection modeling. |

---

## Project Structure

```text
cs50p-project/
├── app.py              # Interactive Streamlit web dashboard (v2.0)
├── project.py          # Core CLI finance analyzer & helper functions (v1.0)
├── test_project.py     # Unit tests using pytest
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
