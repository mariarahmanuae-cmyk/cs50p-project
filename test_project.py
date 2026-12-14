import csv
import pytest
from project import (
    categorize_transaction,
    parse_transactions,
    analyze_budgets,
    export_monthly_report,
)


def test_categorize_transaction():
    assert categorize_transaction("CARREFOUR HYPERMARKET") == "Groceries"
    assert categorize_transaction("starbucks coffee shop") == "Dining & Coffee"
    assert categorize_transaction("ADNOC Service Station") == "Transport & Fuel"
    assert categorize_transaction("Coursera Python Course") == "Education"
    assert categorize_transaction("Random Local Corner Shop") == "Uncategorized"
    assert categorize_transaction("") == "Uncategorized"


def test_parse_transactions(tmp_path):
    csv_file = tmp_path / "test_statement.csv"
    csv_file.write_text(
        "Date,Description,Amount\n"
        "2026-11-01,LULU HYPERMARKET,-120.50\n"
        "2026-11-05,SALARY DEPOSIT,2000.00\n"
        "2026-12-01,UBER TRIP,-35.00\n",
        encoding="utf-8",
    )

    # Parse all rows
    all_tx = parse_transactions(str(csv_file))
    assert len(all_tx) == 3
    assert all_tx[0]["category"] == "Groceries"
    assert all_tx[1]["type"] == "Income"

    # Filter by month
    nov_tx = parse_transactions(str(csv_file), month_filter="2026-11")
    assert len(nov_tx) == 2

    # Invalid month format raises ValueError
    with pytest.raises(ValueError):
        parse_transactions(str(csv_file), month_filter="Nov-2026")

    # Missing file raises FileNotFoundError
    with pytest.raises(FileNotFoundError):
        parse_transactions(str(tmp_path / "nonexistent.csv"))


def test_analyze_budgets():
    sample_tx = [
        {"date": "2026-11-01", "description": "Salary", "amount": 1000.0, "type": "Income", "category": "Income"},
        {"date": "2026-11-02", "description": "Carrefour", "amount": -300.0, "type": "Expense", "category": "Groceries"},
        {"date": "2026-11-03", "description": "Amazon", "amount": -250.0, "type": "Expense", "category": "Shopping & Tech"},
        {"date": "2026-11-04", "description": "Starbucks", "amount": -90.0, "type": "Expense", "category": "Dining & Coffee"},
    ]
    sample_budgets = {
        "Groceries": 250.0,        # Overrun (300 > 250)
        "Shopping & Tech": 500.0,  # OK (50%)
        "Dining & Coffee": 100.0,  # Warning (90%)
    }

    result = analyze_budgets(sample_tx, sample_budgets)
    assert result["total_income"] == 1000.0
    assert result["total_expenses"] == 640.0
    assert result["net_savings"] == 360.0
    assert result["savings_rate"] == 36.0

    status_map = {item["category"]: item["status"] for item in result["breakdown"]}
    assert status_map["Groceries"] == "OVERRUN"
    assert status_map["Dining & Coffee"] == "WARNING"
    assert status_map["Shopping & Tech"] == "OK"


def test_export_monthly_report(tmp_path):
    report = {
        "breakdown": [
            {
                "category": "Groceries",
                "spent": 300.0,
                "budget": 250.0,
                "variance": -50.0,
                "utilization": 120.0,
                "status": "OVERRUN",
            }
        ]
    }
    out_file = tmp_path / "summary.csv"
    export_monthly_report(report, str(out_file))

    assert out_file.is_file()
    with out_file.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1
    assert rows[0]["category"] == "Groceries"
    assert rows[0]["status"] == "OVERRUN"
