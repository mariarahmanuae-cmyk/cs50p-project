import argparse
import csv
from datetime import datetime
import json
import re
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

# Regex rule engine mapping merchant patterns to clean spending categories
CATEGORY_PATTERNS = {
    "Groceries": r"(carrefour|lulu|spinneys|waitrose|supermarket|grocer|mart)",
    "Dining & Coffee": r"(starbucks|costa|talabat|deliveroo|zomato|mcdonald|kfc|cafe|restaurant|coffee)",
    "Transport & Fuel": r"(adnoc|enoc|eppco|uber|careem|taxi|rta|salik|fuel|petrol|metro)",
    "Utilities & Telecom": r"(etisalat|du\b|dewa|addc|water|electricity|internet|telecom|bill)",
    "Education": r"(coursera|udemy|edx|university|tuition|book|kinokuniya|jarir|course)",
    "Shopping & Tech": r"(amazon|noon|apple|ikea|sharaf|electronics|mall|zara|h&m)",
    "Entertainment": r"(vox|cinema|netflix|spotify|playstation|steam|game|park)",
}

DEFAULT_BUDGETS = {
    "Groceries": 500.0,
    "Dining & Coffee": 150.0,
    "Transport & Fuel": 200.0,
    "Utilities & Telecom": 250.0,
    "Education": 300.0,
    "Shopping & Tech": 350.0,
    "Entertainment": 100.0,
    "Uncategorized": 150.0,
}


def main():
    parser = argparse.ArgumentParser(
        description="FinSight CLI — Personal Finance & Expense Analyzer"
    )
    parser.add_argument(
        "csv_file",
        nargs="?",
        default="sample_bank.csv",
        help="Path to bank statement CSV file (default: sample_bank.csv)",
    )
    parser.add_argument(
        "-b",
        "--budgets",
        default="budgets.json",
        help="Path to category budgets JSON file (default: budgets.json)",
    )
    parser.add_argument(
        "-m",
        "--month",
        help="Filter transactions by YYYY-MM (e.g., 2026-11)",
    )
    parser.add_argument(
        "-o",
        "--export",
        help="Export monthly summary report to a CSV or TXT file",
    )
    args = parser.parse_args()

    console = Console()

    try:
        transactions = parse_transactions(args.csv_file, month_filter=args.month)
    except FileNotFoundError:
        console.print(f"[bold red]Error:[/bold red] File '{args.csv_file}' not found.")
        sys.exit(1)
    except ValueError as e:
        console.print(f"[bold red]Data Error:[/bold red] {e}")
        sys.exit(1)

    if not transactions:
        console.print("[yellow]No transactions matched your criteria.[/yellow]")
        sys.exit(0)

    budgets = load_or_init_budgets(args.budgets)
    report = analyze_budgets(transactions, budgets)

    render_dashboard(console, report, args.csv_file, args.month)

    if args.export:
        export_monthly_report(report, args.export)
        console.print(f"\n[bold green]✔ Report exported successfully to {args.export}[/bold green]")


def categorize_transaction(description: str) -> str:
    """Classify a merchant description into a category using case-insensitive regex."""
    if not description or not isinstance(description, str):
        return "Uncategorized"

    cleaned = description.strip()
    for category, pattern in CATEGORY_PATTERNS.items():
        if re.search(pattern, cleaned, re.IGNORECASE):
            return category
    return "Uncategorized"


def parse_transactions(filepath: str, month_filter: str | None = None) -> list[dict]:
    """Read and validate bank transactions from CSV, tagging each with a category."""
    path = Path(filepath)
    if not path.is_file():
        raise FileNotFoundError(f"CSV file does not exist: {filepath}")

    if month_filter and not re.match(r"^\d{4}-\d{2}$", month_filter):
        raise ValueError("Month filter must follow YYYY-MM format (e.g., 2026-11).")

    transactions = []
    with path.open(mode="r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required_cols = {"Date", "Description", "Amount"}
        if not reader.fieldnames or not required_cols.issubset(set(reader.fieldnames)):
            raise ValueError("CSV must contain Date, Description, and Amount headers.")

        for row_num, row in enumerate(reader, start=2):
            date_str = row["Date"].strip()
            desc = row["Description"].strip()
            raw_amount = row["Amount"].strip().replace(",", "")

            if month_filter and not date_str.startswith(month_filter):
                continue

            try:
                amount = float(raw_amount)
            except ValueError:
                raise ValueError(f"Invalid numeric amount on row {row_num}: '{raw_amount}'")

            tx_type = "Income" if amount >= 0 else "Expense"
            category = "Income" if amount >= 0 else categorize_transaction(desc)

            transactions.append(
                {
                    "date": date_str,
                    "description": desc,
                    "amount": amount,
                    "type": tx_type,
                    "category": category,
                }
            )

    return transactions


def analyze_budgets(transactions: list[dict], budgets: dict[str, float]) -> dict:
    """Aggregate income/expenses, compute savings rate, and flag budget overruns."""
    total_income = 0.0
    total_expenses = 0.0
    category_totals: dict[str, float] = {}

    for tx in transactions:
        amt = tx["amount"]
        if amt >= 0:
            total_income += amt
        else:
            spent = abs(amt)
            total_expenses += spent
            cat = tx["category"]
            category_totals[cat] = round(category_totals.get(cat, 0.0) + spent, 2)

    net_savings = round(total_income - total_expenses, 2)
    savings_rate = round((net_savings / total_income) * 100, 1) if total_income > 0 else 0.0

    breakdown = []
    all_categories = sorted(set(budgets.keys()) | set(category_totals.keys()))

    for cat in all_categories:
        spent = category_totals.get(cat, 0.0)
        limit = float(budgets.get(cat, 0.0))
        variance = round(limit - spent, 2)
        utilization = round((spent / limit) * 100, 1) if limit > 0 else (100.0 if spent > 0 else 0.0)

        if spent == 0 and limit == 0:
            continue

        if limit > 0 and spent > limit:
            status = "OVERRUN"
        elif limit > 0 and utilization >= 85.0:
            status = "WARNING"
        else:
            status = "OK"

        breakdown.append(
            {
                "category": cat,
                "spent": spent,
                "budget": limit,
                "variance": variance,
                "utilization": utilization,
                "status": status,
            }
        )

    # Sort categories by highest spending first
    breakdown.sort(key=lambda x: x["spent"], reverse=True)

    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "net_savings": net_savings,
        "savings_rate": savings_rate,
        "transaction_count": len(transactions),
        "breakdown": breakdown,
    }


def export_monthly_report(report: dict, output_path: str) -> None:
    """Export structured category analysis to CSV format."""
    path = Path(output_path)
    with path.open(mode="w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["category", "spent", "budget", "variance", "utilization", "status"],
        )
        writer.writeheader()
        for row in report["breakdown"]:
            writer.writerow(row)


def load_or_init_budgets(budget_path: str) -> dict[str, float]:
    """Load category budget caps from JSON, creating a default file if missing."""
    path = Path(budget_path)
    if not path.is_file():
        with path.open(mode="w", encoding="utf-8") as f:
            json.dump(DEFAULT_BUDGETS, f, indent=4)
        return DEFAULT_BUDGETS.copy()

    with path.open(mode="r", encoding="utf-8") as f:
        return json.load(f)


def render_dashboard(console: Console, report: dict, source: str, month: str | None) -> None:
    """Display a formatted terminal financial dashboard using Rich."""
    period_label = month if month else "All Available Dates"
    summary_text = (
        f"[bold]Source:[/bold] {source}   |   [bold]Period:[/bold] {period_label}   |   "
        f"[bold]Transactions:[/bold] {report['transaction_count']}\n\n"
        f"[green]Total Income:[/green]   {report['total_income']:,.2f}\n"
        f"[red]Total Expenses:[/red] {report['total_expenses']:,.2f}\n"
        f"[cyan]Net Savings:[/cyan]    {report['net_savings']:,.2f} ({report['savings_rate']}%)"
    )
    console.print(Panel(summary_text, title="[bold white]FinSight Financial Overview[/bold white]", box=box.ROUNDED))

    table = Table(title="Category Budget & Spending Breakdown", box=box.SIMPLE_HEAVY)
    table.add_column("Category", style="bold")
    table.add_column("Spent", justify="right")
    table.add_column("Budget", justify="right")
    table.add_column("Remaining / Over", justify="right")
    table.add_column("Usage %", justify="right")
    table.add_column("Status", justify="center")

    for item in report["breakdown"]:
        status = item["status"]
        if status == "OVERRUN":
            badge = "[bold white on red] OVERRUN [/bold white on red]"
            var_str = f"[red]{item['variance']:+,.2f}[/red]"
        elif status == "WARNING":
            badge = "[bold black on yellow] WARNING [/bold black on yellow]"
            var_str = f"[yellow]{item['variance']:+,.2f}[/yellow]"
        else:
            badge = "[bold green]OK[/bold green]"
            var_str = f"[green]{item['variance']:+,.2f}[/green]"

        table.add_row(
            item["category"],
            f"{item['spent']:,.2f}",
            f"{item['budget']:,.2f}",
            var_str,
            f"{item['utilization']:.1f}%",
            badge,
        )

    console.print(table)
def normalize_date(raw_date: str) -> str:
    """Parse common date formats and return ISO YYYY-MM-DD, or the original string."""
    raw = str(raw_date).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return raw


def parse_amount_row(row: dict) -> float | None:
    """Extract a signed float amount from either Amount or Debit/Credit columns."""
    keys = {k.lower().strip(): k for k in row.keys()}
    if "amount" in keys and str(row[keys["amount"]]).strip() != "":
        val = str(row[keys["amount"]]).replace(",", "").strip()
        try:
            return float(val)
        except ValueError:
            return None

    debit = str(row[keys["debit"]]).replace(",", "").strip() if "debit" in keys else ""
    credit = str(row[keys["credit"]]).replace(",", "").strip() if "credit" in keys else ""
    try:
        d_val = float(debit) if debit else 0.0
        c_val = float(credit) if credit else 0.0
        if debit or credit:
            return c_val - d_val
    except ValueError:
        return None
    return None


def validate_and_deduplicate(transactions: list[dict]) -> tuple[list[dict], dict]:
    """Remove duplicate transactions and return (clean_list, health_stats)."""
    seen = set()
    clean = []
    duplicates = 0

    for tx in transactions:
        norm_date = normalize_date(tx.get("date", ""))
        desc = str(tx.get("description", "")).strip()
        amt = round(float(tx.get("amount", 0.0)), 2)
        key = (norm_date, desc.lower(), amt)

        if key in seen:
            duplicates += 1
            continue
        seen.add(key)

        tx_copy = dict(tx)
        tx_copy["date"] = norm_date
        tx_copy["description"] = desc
        tx_copy["amount"] = amt
        clean.append(tx_copy)

    stats = {
        "total_input": len(transactions),
        "clean_count": len(clean),
        "duplicates_removed": duplicates,
    }
    return clean, stats


def apply_custom_rules(transactions: list[dict], custom_rules: dict[str, str]) -> list[dict]:
    """Override transaction categories when a description matches a custom keyword."""
    if not custom_rules:
        return transactions

    updated = []
    for tx in transactions:
        tx_copy = dict(tx)
        desc_lower = str(tx_copy.get("description", "")).lower()
        for keyword, category in custom_rules.items():
            if keyword.strip().lower() in desc_lower and keyword.strip():
                tx_copy["category"] = category.strip()
                break
        updated.append(tx_copy)
    return updated



if __name__ == "__main__":
    main()

