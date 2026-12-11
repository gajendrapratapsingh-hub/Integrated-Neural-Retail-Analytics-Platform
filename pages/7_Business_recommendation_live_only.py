import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from src.utils.helper import apply_dark_chart_style

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================
st.set_page_config(
    page_title="Live Business Recommendations",
    page_icon="💡",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "live_transactions.csv"
REFRESH_SECONDS = 5

# ==========================================================
# BRIGHT DASHBOARD STYLE
# ==========================================================
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 10% 12%, rgba(250,204,21,.22), transparent 31%),
        radial-gradient(circle at 90% 18%, rgba(236,72,153,.19), transparent 33%),
        radial-gradient(circle at 52% 95%, rgba(59,130,246,.18), transparent 38%),
        linear-gradient(135deg,#fff7ed 0%,#fefce8 26%,#fdf2f8 56%,#eff6ff 100%);
    background-attachment:fixed;
}
.block-container {padding-top:1.4rem;padding-bottom:2rem;max-width:1500px;}
section[data-testid="stSidebar"] {
    background:linear-gradient(180deg,#78350f 0%,#9d174d 48%,#312e81 100%);
}
section[data-testid="stSidebar"] * {color:white;}
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] [data-baseweb="select"] * {color:#111827;}
.dashboard-header {
    background:linear-gradient(120deg,#f59e0b,#ec4899,#7c3aed,#2563eb);
    padding:27px 30px;border-radius:22px;color:white;margin-bottom:23px;
    box-shadow:0 14px 34px rgba(124,58,237,.24);
}
.dashboard-title {font-size:35px;font-weight:850;margin:0;}
.dashboard-subtitle {font-size:16px;margin:8px 0 0 0;opacity:.95;}
.section-title {
    font-size:23px;font-weight:800;color:#4c1d95;
    border-left:6px solid #ec4899;padding-left:12px;margin:26px 0 13px;
}
.kpi-card {
    background:rgba(255,255,255,.9);border:1px solid rgba(255,255,255,.9);
    border-radius:17px;padding:17px 16px;min-height:125px;
    box-shadow:0 8px 23px rgba(30,41,59,.09);
}
.kpi-icon {font-size:26px;}
.kpi-label {font-size:13px;font-weight:700;color:#64748b;margin-top:4px;}
.kpi-value {font-size:25px;font-weight:850;color:#0f172a;margin-top:5px;}
.kpi-note {font-size:11px;color:#be185d;font-weight:650;margin-top:3px;}
.insight-card {
    background:rgba(255,255,255,.9);border-radius:15px;padding:17px 19px;
    margin-bottom:11px;border-left:6px solid #7c3aed;
    box-shadow:0 7px 20px rgba(30,41,59,.08);color:#1e293b;
}
.priority-high {border-left-color:#ef4444;}
.priority-medium {border-left-color:#f59e0b;}
.priority-low {border-left-color:#10b981;}
div[data-testid="stPlotlyChart"] {
    background:rgba(255,255,255,.82);border-radius:17px;padding:7px;
    box-shadow:0 7px 22px rgba(30,41,59,.08);
}
div[data-testid="stDataFrame"] {border-radius:14px;overflow:hidden;}
.stDownloadButton button {
    width:100%;background:linear-gradient(90deg,#f59e0b,#ec4899,#7c3aed);
    color:white;border:0;border-radius:11px;font-weight:700;
}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

# ==========================================================
# HEADER AND REFRESH
# ==========================================================
st.markdown("""
<div class="dashboard-header">
  <p class="dashboard-title">💡 Live Business Recommendation Dashboard</p>
  <p class="dashboard-subtitle">Turn incoming sales transactions into practical, evidence-based retail actions.</p>
</div>
""", unsafe_allow_html=True)

try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=REFRESH_SECONDS * 1000, key="live_business_refresh")
except ImportError:
    st.caption("Install streamlit-autorefresh to enable automatic 5-second refresh.")

# ==========================================================
# LOAD LIVE FEED
# ==========================================================
@st.cache_data(ttl=2)
def load_live_data(file_path, modified_time):
    return pd.read_csv(file_path)

if not DATA_FILE.exists():
    st.error(f"Live transaction file not found: {DATA_FILE}")
    st.info("Start `python simulate_live_feed.py`. It should create live_transactions.csv beside this page.")
    st.stop()

try:
    data = load_live_data(str(DATA_FILE), DATA_FILE.stat().st_mtime)
except Exception as error:
    st.error(f"Could not read live_transactions.csv: {error}")
    st.stop()

required_columns = ["InvoiceNo", "StockCode", "Description", "Quantity", "UnitPrice", "InvoiceDate"]
missing = [col for col in required_columns if col not in data.columns]
if missing:
    st.error("The live feed is missing required columns: " + ", ".join(missing))
    st.stop()

data["InvoiceNo"] = data["InvoiceNo"].fillna("Unknown").astype(str)
data["StockCode"] = data["StockCode"].fillna("Unknown").astype(str)
data["Description"] = data["Description"].fillna("Unknown Product").astype(str)
data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
data["UnitPrice"] = pd.to_numeric(data["UnitPrice"], errors="coerce")
data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce")
data = data.dropna(subset=["Quantity", "UnitPrice", "InvoiceDate"])
# Exclude cancellations/returns and invalid prices from sales recommendations.
sales = data[(data["Quantity"] > 0) & (data["UnitPrice"] > 0)].copy()

if sales.empty:
    st.warning("No valid positive-quantity sales are available yet. Wait for the live simulator to add transactions.")
    st.stop()

sales["Revenue"] = sales["Quantity"] * sales["UnitPrice"]
latest_time = sales["InvoiceDate"].max()
first_time = sales["InvoiceDate"].min()

# ==========================================================
# SIDEBAR FILTERS
# ==========================================================
with st.sidebar:
    st.markdown("## 🎛️ Live Recommendation Filters")
    st.caption("All recommendations are calculated from the current live feed.")
    product_list = sorted(sales["Description"].unique().tolist())
    chosen_products = st.multiselect(
        "Products",
        options=product_list,
        default=[],
        help="Leave empty to include every product."
    )
    priority_filter = st.multiselect(
        "Priority",
        options=["High", "Medium", "Low"],
        default=["High", "Medium", "Low"]
    )
    search_term = st.text_input("Search recommendation or product", placeholder="Enter a keyword")
    st.markdown("---")
    st.markdown("### Priority guide")
    st.write("🔴 **High:** Review promptly")
    st.write("🟠 **Medium:** Plan an action")
    st.write("🟢 **Low:** Monitor or consider")

filtered_sales = sales.copy()
if chosen_products:
    filtered_sales = filtered_sales[filtered_sales["Description"].isin(chosen_products)]

if filtered_sales.empty:
    st.warning("No live sales match the selected product filter.")
    st.stop()

# ==========================================================
# PRODUCT-LEVEL LIVE METRICS
# ==========================================================
product_summary = (
    filtered_sales.groupby(["StockCode", "Description"], as_index=False)
    .agg(
        UnitsSold=("Quantity", "sum"),
        Revenue=("Revenue", "sum"),
        AverageUnitPrice=("UnitPrice", "mean"),
        MinUnitPrice=("UnitPrice", "min"),
        MaxUnitPrice=("UnitPrice", "max"),
        TransactionRows=("InvoiceNo", "count"),
        DistinctOrders=("InvoiceNo", "nunique")
    )
)
product_summary["PriceSpread"] = product_summary["MaxUnitPrice"] - product_summary["MinUnitPrice"]

# Classify relative product movement in this feed; not absolute stock velocity.
if len(product_summary) >= 3:
    low_cut = product_summary["UnitsSold"].quantile(0.33)
    high_cut = product_summary["UnitsSold"].quantile(0.67)
    product_summary["Movement"] = product_summary["UnitsSold"].apply(
        lambda x: "Fast-moving" if x >= high_cut else ("Slow-moving" if x <= low_cut else "Moderate")
    )
elif len(product_summary) == 2:
    product_summary["Movement"] = product_summary["UnitsSold"].rank(method="first").apply(
        lambda rank: "Fast-moving" if rank == 2 else "Slow-moving"
    )
else:
    product_summary["Movement"] = "Insufficient comparison"

# Customer metrics are only calculated if CustomerID is available.
customer_count = 0
if "CustomerID" in filtered_sales.columns:
    customer_values = filtered_sales["CustomerID"].dropna()
    customer_count = customer_values.nunique()

# ==========================================================
# LIVE BUSINESS SNAPSHOT
# ==========================================================
st.markdown('<div class="section-title">🟢 Live Business Snapshot</div>', unsafe_allow_html=True)
st.caption(
    f"Feed window: {first_time:%d %b %Y %H:%M:%S} – {latest_time:%d %b %Y %H:%M:%S}. "
    f"Auto-refresh: every {REFRESH_SECONDS} seconds when streamlit-autorefresh is installed."
)

total_orders = filtered_sales["InvoiceNo"].nunique()
total_products = filtered_sales["StockCode"].nunique()
total_units = filtered_sales["Quantity"].sum()
total_revenue = filtered_sales["Revenue"].sum()
avg_order_value = total_revenue / total_orders if total_orders else 0
high_movement_products = int((product_summary["Movement"] == "Fast-moving").sum())

kpis = [
    ("🧾", "Live Orders", f"{total_orders:,}", "Distinct invoice numbers"),
    ("📦", "Products Sold", f"{total_products:,}", "Distinct stock codes"),
    ("🛒", "Units Sold", f"{total_units:,.0f}", "Positive quantity"),
    ("💰", "Live Revenue", f"{total_revenue:,.2f}", "Quantity × unit price"),
    ("🧮", "Average Order Value", f"{avg_order_value:,.2f}", "Revenue ÷ live orders"),
    ("🚀", "Fast-moving Products", f"{high_movement_products:,}", "Relative to current feed"),
]
cols = st.columns(6)
for col, (icon, label, value, note) in zip(cols, kpis):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
          <div class="kpi-icon">{icon}</div>
          <div class="kpi-label">{label}</div>
          <div class="kpi-value">{value}</div>
          <div class="kpi-note">{note}</div>
        </div>
        """, unsafe_allow_html=True)

# ==========================================================
# CREATE EVIDENCE-BASED RECOMMENDATIONS
# ==========================================================
recommendations = []

def add_recommendation(priority, area, product, evidence, recommendation_text):
    recommendations.append({
        "Priority": priority,
        "Business Area": area,
        "Product": product,
        "Live Evidence": evidence,
        "Recommended Action": recommendation_text
    })

if not product_summary.empty:
    max_units = product_summary["UnitsSold"].max()
    min_units = product_summary["UnitsSold"].min()
    total_product_units = product_summary["UnitsSold"].sum()

    for _, row in product_summary.iterrows():
        product_name = row["Description"]
        code = row["StockCode"]
        units = row["UnitsSold"]
        revenue = row["Revenue"]
        movement = row["Movement"]
        avg_price = row["AverageUnitPrice"]

        if movement == "Fast-moving":
            add_recommendation(
                "High", "Demand & Inventory", product_name,
                f"{units:,.0f} units sold; revenue {revenue:,.2f} in the observed feed.",
                "Review current stock and replenishment needs. The feed indicates relatively strong sales, but on-hand inventory and supplier lead time must be checked before ordering."
            )
        elif movement == "Slow-moving":
            add_recommendation(
                "Low", "Product Performance", product_name,
                f"{units:,.0f} units sold; revenue {revenue:,.2f} in the observed feed.",
                "Monitor this product's sales and review its placement or promotion. Do not apply a discount until margin and campaign costs are checked."
            )

        if row["PriceSpread"] > 0:
            spread_pct = (row["PriceSpread"] / avg_price * 100) if avg_price else 0
            if spread_pct >= 20:
                add_recommendation(
                    "Medium", "Pricing Review", product_name,
                    f"Observed unit prices range from {row['MinUnitPrice']:,.2f} to {row['MaxUnitPrice']:,.2f} (spread {spread_pct:.1f}% of average price).",
                    "Check whether the price variation is intentional, such as promotions or different selling conditions. Confirm pricing rules before changing the product price."
                )

# Overall revenue concentration recommendation
if len(product_summary) >= 2 and total_revenue > 0:
    top_product = product_summary.loc[product_summary["Revenue"].idxmax()]
    top_share = top_product["Revenue"] / total_revenue * 100
    if top_share >= 40:
        add_recommendation(
            "Medium", "Revenue Concentration", top_product["Description"],
            f"This product contributes {top_share:.1f}% of revenue in the filtered live feed.",
            "Monitor availability and sales continuity for this key revenue contributor. Review the wider product mix to understand concentration risk."
        )

# Customer follow-up recommendation, only if customer identifiers exist.
if "CustomerID" in filtered_sales.columns:
    customer_orders = (
        filtered_sales.dropna(subset=["CustomerID"])
        .groupby("CustomerID")
        .agg(Orders=("InvoiceNo", "nunique"), Revenue=("Revenue", "sum"))
    )
    if not customer_orders.empty:
        repeat_customers = int((customer_orders["Orders"] > 1).sum())
        if repeat_customers > 0:
            add_recommendation(
                "Low", "Customer Engagement", "Repeat customers",
                f"{repeat_customers:,} customers have more than one distinct order in the observed feed.",
                "Review repeat-customer purchasing patterns and consider a loyalty or retention campaign. This feed window alone is not enough to label customers as churn risks."
            )

# Fallback when the feed has too little variation to generate rule-based insights.
if not recommendations:
    add_recommendation(
        "Low", "Data Monitoring", "Current live feed",
        f"{len(filtered_sales):,} valid transaction rows are currently available.",
        "Continue collecting transactions. More observations are needed before making reliable product-level comparisons or business recommendations."
    )

recommendation_df = pd.DataFrame(recommendations)

if search_term.strip():
    term = search_term.strip()
    search_mask = recommendation_df.astype(str).apply(
        lambda col: col.str.contains(term, case=False, na=False)
    ).any(axis=1)
    recommendation_df = recommendation_df[search_mask]

recommendation_df = recommendation_df[
    recommendation_df["Priority"].isin(priority_filter)
].copy()

priority_order = pd.CategoricalDtype(["High", "Medium", "Low"], ordered=True)
if not recommendation_df.empty:
    recommendation_df["Priority"] = recommendation_df["Priority"].astype(priority_order)
    recommendation_df = recommendation_df.sort_values("Priority")
    recommendation_df["Priority"] = recommendation_df["Priority"].astype(str)

# ==========================================================
# RECOMMENDATION KPIs
# ==========================================================
st.markdown('<div class="section-title">📌 Live Recommendation Summary</div>', unsafe_allow_html=True)

total_recs = len(recommendation_df)
high_count = int((recommendation_df["Priority"] == "High").sum()) if total_recs else 0
medium_count = int((recommendation_df["Priority"] == "Medium").sum()) if total_recs else 0
low_count = int((recommendation_df["Priority"] == "Low").sum()) if total_recs else 0
high_rate = high_count / total_recs * 100 if total_recs else 0

rec_kpis = [
    ("💡", "Recommendations", f"{total_recs:,}", "Based on current filters"),
    ("🚨", "High Priority", f"{high_count:,}", "Review promptly"),
    ("⚠️", "Medium Priority", f"{medium_count:,}", "Plan follow-up"),
    ("✅", "Low Priority", f"{low_count:,}", "Monitor or consider"),
    ("📈", "High Priority Share", f"{high_rate:.1f}%", "Share of displayed recommendations"),
]
cols = st.columns(5)
for col, (icon, label, value, note) in zip(cols, rec_kpis):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
          <div class="kpi-icon">{icon}</div>
          <div class="kpi-label">{label}</div>
          <div class="kpi-value">{value}</div>
          <div class="kpi-note">{note}</div>
        </div>
        """, unsafe_allow_html=True)

# ==========================================================
# CHARTS
# ==========================================================
chart_left, chart_right = st.columns(2)
with chart_left:
    st.markdown('<div class="section-title">🥧 Priority Distribution</div>', unsafe_allow_html=True)
    priority_counts = (
        recommendation_df["Priority"].value_counts()
        .reindex(["High", "Medium", "Low"], fill_value=0)
        .rename_axis("Priority").reset_index(name="Count")
    )
    pie = px.pie(
        priority_counts, names="Priority", values="Count", hole=.48,
        color="Priority",
        color_discrete_map={"High": "#ef4444", "Medium": "#f59e0b", "Low": "#10b981"},
        title="Current recommendation priorities"
    )
    pie.update_layout(height=390, paper_bgcolor="rgba(0,0,0,0)")
    pie.update_traces(textinfo="percent+label")
    pie = apply_dark_chart_style(pie)
    st.plotly_chart(pie, use_container_width=True)

with chart_right:
    st.markdown('<div class="section-title">📊 Product Demand</div>', unsafe_allow_html=True)
    movement_counts = (
        product_summary["Movement"].value_counts()
        .rename_axis("Movement").reset_index(name="Products")
    )
    bar = px.bar(
        movement_counts, x="Movement", y="Products", color="Movement",
        color_discrete_map={
            "Fast-moving": "#10b981",
            "Moderate": "#f59e0b",
            "Slow-moving": "#ec4899",
            "Insufficient comparison": "#64748b"
        },
        text="Products", title="Product movement within the live feed"
    )
    bar.update_layout(height=390, showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.55)")
    bar.update_traces(textposition="outside")
    bar = apply_dark_chart_style(bar)
    st.plotly_chart(bar, use_container_width=True)

# ==========================================================
# ACTIONABLE RECOMMENDATIONS
# ==========================================================
st.markdown('<div class="section-title">🤖 Actionable Business Recommendations</div>', unsafe_allow_html=True)

if recommendation_df.empty:
    st.info("No recommendations match the selected priority and search filters.")
else:
    for _, rec in recommendation_df.iterrows():
        priority = rec["Priority"]
        css_class = {"High": "priority-high", "Medium": "priority-medium", "Low": "priority-low"}.get(priority, "")
        emoji = {"High": "🚨", "Medium": "⚠️", "Low": "✅"}.get(priority, "💡")
        st.markdown(f"""
        <div class="insight-card {css_class}">
          <div style="font-size:16px;font-weight:800;">{emoji} {priority} · {rec['Business Area']} · {rec['Product']}</div>
          <div style="margin-top:7px;"><b>Live evidence:</b> {rec['Live Evidence']}</div>
          <div style="margin-top:6px;"><b>Suggested action:</b> {rec['Recommended Action']}</div>
        </div>
        """, unsafe_allow_html=True)

# ==========================================================
# PRODUCT PERFORMANCE TABLE
# ==========================================================
st.markdown('<div class="section-title">📦 Live Product Performance</div>', unsafe_allow_html=True)
st.dataframe(
    product_summary.sort_values("Revenue", ascending=False),
    use_container_width=True,
    hide_index=True,
    height=380,
    column_config={
        "StockCode": st.column_config.TextColumn("Stock Code"),
        "Description": st.column_config.TextColumn("Product"),
        "UnitsSold": st.column_config.NumberColumn("Units Sold", format="%.0f"),
        "Revenue": st.column_config.NumberColumn("Revenue", format="%.2f"),
        "AverageUnitPrice": st.column_config.NumberColumn("Average Unit Price", format="%.2f"),
        "MinUnitPrice": st.column_config.NumberColumn("Minimum Unit Price", format="%.2f"),
        "MaxUnitPrice": st.column_config.NumberColumn("Maximum Unit Price", format="%.2f"),
        "PriceSpread": st.column_config.NumberColumn("Price Spread", format="%.2f"),
    }
)

# ==========================================================
# RECENT TRANSACTIONS
# ==========================================================
st.markdown('<div class="section-title">🧾 Latest Live Transactions</div>', unsafe_allow_html=True)
recent_columns = ["InvoiceDate", "InvoiceNo", "StockCode", "Description", "Quantity", "UnitPrice", "Revenue"]
if "CustomerID" in filtered_sales.columns:
    recent_columns.insert(2, "CustomerID")
recent = filtered_sales.sort_values("InvoiceDate", ascending=False)[recent_columns].head(30)
st.dataframe(
    recent, use_container_width=True, hide_index=True, height=350,
    column_config={
        "InvoiceDate": st.column_config.DatetimeColumn("Transaction Time"),
        "Quantity": st.column_config.NumberColumn("Quantity", format="%.0f"),
        "UnitPrice": st.column_config.NumberColumn("Unit Price", format="%.2f"),
        "Revenue": st.column_config.NumberColumn("Revenue", format="%.2f"),
    }
)

# ==========================================================
# DOWNLOAD
# ==========================================================
st.markdown('<div class="section-title">⬇️ Export Live Recommendations</div>', unsafe_allow_html=True)
csv_bytes = recommendation_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download Live Business Recommendations",
    data=csv_bytes,
    file_name="live_business_recommendations.csv",
    mime="text/csv"
)

st.info(
    "Method note: Recommendations are generated using transparent rules from the transactions currently present in live_transactions.csv. "
    "They are not outputs from a newly trained AI model. Fast/slow movement is relative to the products in this feed, "
    "and this file does not include stock-on-hand, supplier lead times, product costs or profit margins. "
    "Check those business records before making inventory, pricing or discount decisions."
)

st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#475569;padding:12px;'>"
    "<b>NeuralRetail – AI-Powered Retail Analytics Platform</b><br>"
    "Live Business Recommendation and Decision Support Module</div>",
    unsafe_allow_html=True
)
