# 🌸 FinSight – Personal Finance & Expense Analyzer

A Python-based personal finance application that helps users track expenses, monitor monthly budgets, and understand their spending habits through an interactive web dashboard.

🌐 **Live Demo:** [Open FinSight Web](YOUR-LIVE-APP-LINK)

---

## 📌 Overview

FinSight is a personal finance and expense tracking application designed to make managing money simpler. It takes bank statement data in CSV format, automatically categorizes transactions, and provides a clear overview of income, expenses, savings, and monthly spending.

The application offers two ways to use it:
- **Streamlit Web Dashboard:** An interactive interface for uploading bank statements, managing budgets, and viewing financial summaries.
- **Command-Line Interface (CLI):** A terminal-based version for analyzing transactions, filtering monthly data, and exporting reports.

FinSight does not require users to connect their bank accounts or share banking credentials with external services. All financial analysis is performed using the CSV files provided by the user.

## ✨ Key Features

- **Automatic Transaction Categorization:** Organizes transactions into spending categories using regular expression-based matching.
- **Monthly Expense Tracking:** Tracks income and expenses with optional monthly filtering.
- **Budget Monitoring:** Allows users to set monthly spending limits for different categories.
- **Budget Alerts:** Identifies spending levels as OK, WARNING, or OVERRUN.
- **Financial Insights:** Calculates total income, expenses, net savings, and savings rate.
- **Interactive Dashboard:** Displays financial summaries and spending visualizations through Streamlit.
- **CSV Report Export:** Generates downloadable monthly expense reports.
- **Privacy-Focused:** Works with uploaded CSV statements without requiring external banking integrations.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web dashboard |
| Pandas | Data processing and analysis |
| Rich | Formatted CLI output |
| Pytest | Automated testing |
| Regular Expressions | Transaction categorization |
| JSON | Budget configuration |
| CSV | Financial data storage and reporting |

## 📂 Project Structure

```text
FinSight/
│
├── app.py                  # Streamlit web application
├── project.py              # Core analytics engine and CLI
├── test_project.py         # Automated test suite
├── budgets.json            # Monthly budget configuration
├── sample_bank.csv         # Sample transaction dataset
├── requirements.txt        # Project dependencies
│
└── .streamlit/
    └── config.toml         # Dashboard theme configuration
```

## ⚙️ How It Works

### 1. Upload Bank Statements
Users upload a bank statement in CSV format. The application reads and validates the file before processing the transactions.

### 2. Categorize Transactions
Transactions are automatically assigned to spending categories based on merchant descriptions and predefined regular expression patterns.

For example:
- Carrefour → Groceries
- ADNOC → Transportation
- Restaurants → Food & Dining

### 3. Analyze Spending
The analytics engine calculates:
- Total income
- Total expenses
- Net savings
- Savings rate
- Category-wise spending

### 4. Monitor Budgets
Users can customize monthly budgets for different spending categories.

FinSight uses three budget statuses:

| Status | Meaning |
|---|---|
| 🟢 OK | Spending is below 85% of the budget |
| 🟡 WARNING | Spending has reached at least 85% of the budget |
| 🔴 OVERRUN | Spending has exceeded the budget |

### 5. Export Reports
Users can export monthly financial summaries as CSV files for record-keeping and further analysis.

## 🏗️ Architecture & Design Decisions

### Shared Analytics Engine

The core financial calculations are separated from the user interface. Both the Streamlit dashboard and CLI use the same transaction-processing and budget-analysis functions.

This avoids duplicated logic and keeps the results consistent across both interfaces.

### Regex-Based Transaction Categorization

Bank transaction descriptions can vary depending on the merchant or payment processor. FinSight uses regular expressions to identify common merchant patterns rather than relying on exact text matches.

### JSON-Based Budget Configuration

Monthly spending limits are stored in `budgets.json`. This allows users to update their budgets without changing the application's source code.

If the configuration file is missing, the application initializes default budget values.

### CSV Data Processing

The application handles common bank statement formatting issues, including UTF-8 BOM encoding and formatted currency values. It also validates the required CSV columns before processing transactions.

## 💻 Installation & Setup

### Prerequisites

- Python 3.9 or later
- pip

### 1. Clone the Repository

```bash
git clone YOUR-GITHUB-REPOSITORY-LINK
```

### 2. Navigate to the Project Folder

```bash
cd FinSight
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Web Application

```bash
streamlit run app.py
```

The application will open in your default browser.

### 5. Run the Command-Line Interface

```bash
python project.py
```

You can also specify a custom CSV file, filter transactions by month, configure budgets, and export reports.

Example:

```bash
python project.py --month 2026-12
```

*Additional CLI options are available for budget configuration and report exporting.*

## 🧪 Testing

FinSight includes an automated test suite using Pytest.

The tests cover:
- Transaction categorization accuracy.
- Monthly date filtering.
- Invalid CSV file handling.
- Budget calculations and spending thresholds.
- CSV report generation.

To run the tests:

```bash
pytest -v
```

## 🔒 Privacy & Data Handling

FinSight does not connect directly to bank accounts or request banking credentials.

Users provide their own CSV statements for analysis. The application processes the supplied data without requiring external banking integrations.

Users should avoid uploading financial statements containing sensitive information to publicly accessible repositories.

## 🚀 Future Improvements

Potential improvements include:

- More advanced spending analytics.
- Custom transaction categories.
- Improved financial trend visualizations.
- Support for additional bank statement formats.
- Monthly spending comparisons.
- More customizable dashboard features.

## 👩‍💻 Author

**Tania Rahman**

FinSight was developed as a personal project to explore Python programming, financial data analysis, transaction processing, and interactive dashboard development.

---

⭐ If you find FinSight useful, consider giving the repository a star!
