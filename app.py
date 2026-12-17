import io
import tempfile
from pathlib import Path
import pandas as pd
import streamlit as st

from project import (
    analyze_budgets,
    apply_custom_rules,
    load_or_init_budgets,
    parse_transactions,
    validate_and_deduplicate,
)

st.set_page_config(page_title="FinSight Web", page_icon="🌸", layout="wide")

# Custom Aesthetic Pink CSS
st.markdown(
    """
    <style>
    /* Soft rounded KPI metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #FFFFFF 0%, #FFEBF2 100%);
        border: 1.5px solid #F7C6D7;
        padding: 16px 20px;
        border-radius: 18px;
        box-shadow: 0 6px 18px rgba(232, 93, 136, 0.08);
    }
    [data-testid="stMetricLabel"] {
        color: #9E4766 !important;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] {
        color: #3D222E !important;
    }
    /* Styled download & action buttons */
    .stDownloadButton > button {
        background-color: #E85D88 !important;
        color: white !important;
        border-radius: 14px !important;
        border: none !important;
        padding: 0.55rem 1.2rem !important;
        font-weight: 600 !important;
    }
    .stDownloadButton > button:hover {
        background-color: #D14772 !important;
    }
    /* Soft border around tables */
    [data-testid="stDataFrame"] {
        border: 1.5px solid #F7C6D7;
        border-radius: 14px;
        overflow: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🌸 FinSight — Personal Finance & Budget Analyzer")
st.caption("Upload a bank statement CSV to categorize transactions, track budget caps, and export monthly reports.")

# 1. Sidebar: Upload CSV, pick month, and customize budgets
with st.sidebar:
    st.header("🌷 1. Upload Statement")
    uploaded_file = st.file_uploader("Upload bank CSV (Date, Description, Amount)", type=["csv"])
    use_sample = st.checkbox("Use sample_bank.csv instead", value=not bool(uploaded_file))

    month_filter = st.text_input("Filter by Month (YYYY-MM)", placeholder="e.g. 2026-11").strip() or None

    st.header("🎀 2. Monthly Category Budgets")
    default_budgets = load_or_init_budgets("budgets.json")
    custom_budgets = {}
    for category, limit in default_budgets.items():
        custom_budgets[category] = st.number_input(
            f"{category}",
            min_value=0.0,
            value=float(limit),
            step=25.0,
        )

    st.header("🏷️ 3. Custom Category Rules (v3.0)")
    rules_text = st.text_area(
        "One rule per line: keyword = Category",
        placeholder="talabat = Food\netisalat = Utilities\ncareem = Transport",
        height=100,
    )
    custom_rules = {}
    for line in rules_text.splitlines():
        if "=" in line:
            kw, cat = line.split("=", 1)
            if kw.strip() and cat.strip():
                custom_rules[kw.strip()] = cat.strip()

# 2. Load transactions using your existing parse_transactions() function
transactions = []
try:
    if uploaded_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="wb") as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = tmp.name
        transactions = parse_transactions(tmp_path, month_filter=month_filter)
        Path(tmp_path).unlink(missing_ok=True)
    elif use_sample and Path("sample_bank.csv").exists():
        transactions = parse_transactions("sample_bank.csv", month_filter=month_filter)
except ValueError as err:
    st.error(f"CSV Error: {err}")
    st.stop()

if not transactions:
    st.info("Upload a CSV file or check 'Use sample_bank.csv instead' in the sidebar to view your dashboard.")
    st.stop()

# 2b. Validate, deduplicate, and apply custom rules (v3.0) for BOTH uploaded & sample CSVs
transactions, health = validate_and_deduplicate(transactions)
transactions = apply_custom_rules(transactions, custom_rules)

if health["duplicates_removed"] > 0:
    st.warning(
        f"Data Validation (v3.0): Removed {health['duplicates_removed']} duplicate "
        f"transaction(s). Analyzing {health['clean_count']} unique rows."
    )
else:
    st.success(
        f"Data Validation (v3.0): All {health['clean_count']} transactions are unique and validated."
    )

# 3. Run your existing analyze_budgets() engine
report = analyze_budgets(transactions, custom_budgets)

# 4. Top KPI Metric Cards
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Income", f"{report['total_income']:,.2f}")
col2.metric("Total Expenses", f"{report['total_expenses']:,.2f}")
col3.metric("Net Savings", f"{report['net_savings']:,.2f}")
col4.metric("Savings Rate", f"{report['savings_rate']:.1f}%")

st.divider()

# 5. Interactive Pink Bar Chart & Budget Breakdown Table
left, right = st.columns([1.1, 1.3])

breakdown_list = next((v for v in report.values() if isinstance(v, list)), [])
breakdown_df = pd.DataFrame(breakdown_list)

with left:
    st.subheader("💗 Spending vs. Budget Limit")
    chart_df = breakdown_df.set_index("category")[["spent", "budget"]]
    st.bar_chart(chart_df, color=["#E85D88", "#F9B4CB"])

with right:
    st.subheader("✨ Category Health Breakdown")
    display_df = breakdown_df.copy()
    display_df["utilization"] = display_df["utilization"].map(lambda x: f"{x:.1f}%")
    st.dataframe(display_df, width="stretch", hide_index=True)

# 6. Export CSV Download Button
csv_buffer = io.StringIO()
breakdown_df.to_csv(csv_buffer, index=False)
st.download_button(
    label="⬇️ Download Monthly Report (CSV)",
    data=csv_buffer.getvalue(),
    file_name=f"finsight_report_{month_filter or 'all'}.csv",
    mime="text/csv",
)

# 7. Categorized Transactions Explorer
with st.expander("💌 View All Categorized Transactions", expanded=False):
    tx_df = pd.DataFrame(transactions)
    st.dataframe(tx_df, width="stretch", hide_index=True)
