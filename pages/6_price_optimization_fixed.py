import streamlit as st
import pandas as pd
import plotly.express as px

from src.utils.helper import apply_dark_chart_style
from pathlib import Path

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================
st.set_page_config(
    page_title="Live Price Analytics",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "live_transactions.csv"
REFRESH_SECONDS = 5  # Automatic dashboard refresh interval

# ==========================================================
# BRIGHT DASHBOARD STYLING
# ==========================================================
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 8% 12%, rgba(250,204,21,.22), transparent 30%),
        radial-gradient(circle at 92% 12%, rgba(236,72,153,.18), transparent 32%),
        radial-gradient(circle at 55% 95%, rgba(59,130,246,.18), transparent 38%),
        linear-gradient(135deg,#fff7ed 0%,#fefce8 28%,#fdf2f8 58%,#eff6ff 100%);
    background-attachment: fixed;
}
.block-container {padding-top:1.4rem; padding-bottom:2rem; max-width:1500px;}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#713f12 0%,#9d174d 48%,#312e81 100%);
}
section[data-testid="stSidebar"] * {color:white;}
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] [data-baseweb="select"] * {color:#111827;}
.live-header {
    background:linear-gradient(115deg,#f59e0b,#ec4899,#7c3aed,#2563eb);
    padding:26px 30px; border-radius:22px; color:white; margin-bottom:22px;
    box-shadow:0 14px 32px rgba(124,58,237,.22);
}
.live-title {font-size:35px;font-weight:850;margin:0;}
.live-subtitle {font-size:16px;margin:7px 0 0 0;opacity:.95;}
.section-title {
    font-size:23px;font-weight:800;color:#4c1d95;
    border-left:6px solid #ec4899;padding-left:12px;
    margin:26px 0 13px 0;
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
# HEADER
# ==========================================================
st.markdown("""
<div class="live-header">
  <p class="live-title">💰 Live Price Analytics Dashboard</p>
  <p class="live-subtitle">Monitor actual selling prices, product demand and revenue from incoming transactions.</p>
</div>
""", unsafe_allow_html=True)

# Refresh control
try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=REFRESH_SECONDS * 1000, key="live_price_refresh")
except ImportError:
    st.caption("Optional: install streamlit-autorefresh to enable automatic 5-second refresh.")

# ==========================================================
# LOAD AND PREPARE LIVE TRANSACTIONS
# ==========================================================
@st.cache_data(ttl=2)
def load_live_data(file_path, modified_time):
    return pd.read_csv(file_path)

if not DATA_FILE.exists():
    st.error(f"Live transaction file not found: {DATA_FILE}")
    st.info("Start `python simulate_live_feed.py` in the project folder. The simulator should create live_transactions.csv beside this page.")
    st.stop()

try:
    live = load_live_data(str(DATA_FILE), DATA_FILE.stat().st_mtime)
except Exception as error:
    st.error(f"Could not read live_transactions.csv: {error}")
    st.stop()

required = ["InvoiceNo", "StockCode", "Description", "Quantity", "UnitPrice", "InvoiceDate"]
missing = [column for column in required if column not in live.columns]
if missing:
    st.error("The live feed is missing required columns: " + ", ".join(missing))
    st.write("Required columns:", required)
    st.stop()

live["Quantity"] = pd.to_numeric(live["Quantity"], errors="coerce")
live["UnitPrice"] = pd.to_numeric(live["UnitPrice"], errors="coerce")
live["InvoiceDate"] = pd.to_datetime(live["InvoiceDate"], errors="coerce")
live["Description"] = live["Description"].fillna("Unknown Product").astype(str)
live["StockCode"] = live["StockCode"].fillna("Unknown").astype(str)
live["InvoiceNo"] = live["InvoiceNo"].fillna("Unknown").astype(str)
live = live.dropna(subset=["Quantity", "UnitPrice", "InvoiceDate"])
live = live[(live["Quantity"] > 0) & (live["UnitPrice"] > 0)].copy()

if live.empty:
    st.warning("No valid positive-quantity sales transactions are available yet. Wait for the simulator to add records.")
    st.stop()

live["Revenue"] = live["Quantity"] * live["UnitPrice"]
live = live.sort_values("InvoiceDate")
latest_time = live["InvoiceDate"].max()
first_time = live["InvoiceDate"].min()

# ==========================================================
# SIDEBAR FILTERS
# ==========================================================
with st.sidebar:
    st.markdown("## 🎛️ Live Price Filters")
    st.caption("These filters apply only to transactions received in the live feed.")
    product_options = sorted(live["Description"].dropna().unique().tolist())
    selected_products = st.multiselect(
        "Products",
        options=product_options,
        default=[],
        help="Leave empty to include all products."
    )
    min_price = float(live["UnitPrice"].min())
    max_price = float(live["UnitPrice"].max())
    if min_price < max_price:
        price_range = st.slider(
            "Selling price range",
            min_value=min_price,
            max_value=max_price,
            value=(min_price, max_price),
            format="%.2f"
        )
    else:
        price_range = (min_price, max_price)
    st.markdown("---")
    st.markdown("### ℹ️ What this page measures")
    st.write("**Selling price:** UnitPrice recorded in each sale.")
    st.write("**Sales revenue:** Quantity × UnitPrice.")
    st.write("**Price comparison:** Observed transaction prices by product.")

filtered = live.copy()
if selected_products:
    filtered = filtered[filtered["Description"].isin(selected_products)]
filtered = filtered[
    filtered["UnitPrice"].between(price_range[0], price_range[1])
].copy()

if filtered.empty:
    st.warning("No live transactions match the selected filters.")
    st.stop()

# ==========================================================
# LIVE STATUS AND KPIs
# ==========================================================
st.markdown(
    f'<div class="section-title">🟢 Live Transaction Snapshot</div>',
    unsafe_allow_html=True
)
st.caption(
    f"Showing live feed records from {first_time:%d %b %Y %H:%M:%S} "
    f"to {latest_time:%d %b %Y %H:%M:%S}. Page refreshes every {REFRESH_SECONDS} seconds when the optional refresh package is installed."
)

total_transactions = filtered["InvoiceNo"].nunique()
unique_products = filtered["StockCode"].nunique()
units_sold = filtered["Quantity"].sum()
total_revenue = filtered["Revenue"].sum()
average_selling_price = filtered["UnitPrice"].mean()
highest_selling_price = filtered["UnitPrice"].max()

kpis = [
    ("🧾", "Transactions", f"{total_transactions:,}", "Distinct invoice numbers"),
    ("📦", "Products Sold", f"{unique_products:,}", "Distinct stock codes"),
    ("🛒", "Units Sold", f"{units_sold:,.0f}", "Total positive quantity"),
    ("💵", "Live Revenue", f"{total_revenue:,.2f}", "Quantity × unit price"),
    ("🏷️", "Average Selling Price", f"{average_selling_price:,.2f}", "Average unit price"),
    ("⭐", "Highest Unit Price", f"{highest_selling_price:,.2f}", "Highest observed price"),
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
# PRICE DISTRIBUTION AND REVENUE TREND
# ==========================================================
st.markdown('<div class="section-title">📊 Live Selling Price Distribution</div>', unsafe_allow_html=True)
left, right = st.columns(2)

with left:
    fig_price = px.histogram(
        filtered, x="UnitPrice", nbins=25,
        title="Distribution of observed unit selling prices",
        labels={"UnitPrice": "Unit selling price", "count": "Transaction rows"},
        color_discrete_sequence=["#ec4899"]
    )
    fig_price.update_layout(height=390, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.55)")
    fig_price.update_xaxes(gridcolor="rgba(148,163,184,.2)")
    fig_price.update_yaxes(gridcolor="rgba(148,163,184,.2)")
    fig_price = apply_dark_chart_style(fig_price)
    st.plotly_chart(fig_price, use_container_width=True)

with right:
    interval = filtered.set_index("InvoiceDate").resample("5min").agg(
        Revenue=("Revenue", "sum"),
        AveragePrice=("UnitPrice", "mean")
    ).reset_index()
    fig_trend = px.line(
        interval, x="InvoiceDate", y="AveragePrice",
        markers=True, title="Average selling price over time",
        labels={"InvoiceDate": "Transaction time", "AveragePrice": "Average unit price"},
        color_discrete_sequence=["#7c3aed"]
    )
    fig_trend.update_layout(height=390, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.55)")
    fig_trend.update_xaxes(gridcolor="rgba(148,163,184,.2)")
    fig_trend.update_yaxes(gridcolor="rgba(148,163,184,.2)")
    fig_trend = apply_dark_chart_style(fig_trend)
    st.plotly_chart(fig_trend, use_container_width=True)

# ==========================================================
# PRODUCT PRICE AND REVENUE COMPARISON
# ==========================================================
st.markdown('<div class="section-title">🏷️ Product-wise Price and Revenue</div>', unsafe_allow_html=True)
product_summary = (
    filtered.groupby(["StockCode", "Description"], as_index=False)
    .agg(
        UnitsSold=("Quantity", "sum"),
        AverageSellingPrice=("UnitPrice", "mean"),
        MinimumSellingPrice=("UnitPrice", "min"),
        MaximumSellingPrice=("UnitPrice", "max"),
        Revenue=("Revenue", "sum"),
        TransactionRows=("InvoiceNo", "count")
    )
)
product_summary["PriceRange"] = (
    product_summary["MaximumSellingPrice"] - product_summary["MinimumSellingPrice"]
)
if product_summary.empty:
    st.warning("No product-level sales are available for the selected filters.")
    st.stop()
top_n = st.slider("Number of products to display", min_value=5, max_value=30, value=10)
top_revenue = product_summary.nlargest(top_n, "Revenue").sort_values("Revenue")
a, b = st.columns(2)

with a:
    fig_products = px.bar(
        top_revenue, x="Revenue", y="Description", orientation="h",
        color="AverageSellingPrice", color_continuous_scale="Plasma",
        title=f"Top {len(top_revenue)} products by live revenue",
        labels={"Revenue": "Revenue", "Description": "Product", "AverageSellingPrice": "Avg. price"}
    )
    fig_products.update_layout(height=470, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.55)")
    fig_products = apply_dark_chart_style(fig_products)
    st.plotly_chart(fig_products, use_container_width=True)

with b:
    fig_scatter = px.scatter(
        product_summary, x="AverageSellingPrice", y="UnitsSold",
        size="Revenue", color="Revenue", hover_name="Description",
        hover_data=["StockCode", "MinimumSellingPrice", "MaximumSellingPrice"],
        color_continuous_scale="Turbo",
        title="Observed average price vs units sold",
        labels={"AverageSellingPrice": "Average unit price", "UnitsSold": "Units sold"}
    )
    fig_scatter.update_layout(height=470, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,.55)")
    fig_scatter = apply_dark_chart_style(fig_scatter)
    st.plotly_chart(fig_scatter, use_container_width=True)

# ==========================================================
# LIVE PRICE REVIEW TABLE
# ==========================================================
st.markdown('<div class="section-title">🔎 Live Product Price Review</div>', unsafe_allow_html=True)
search = st.text_input("Search by product name or stock code", placeholder="Type a product or stock code")
table_data = product_summary.copy()
if search.strip():
    term = search.strip()
    table_data = table_data[
        table_data["Description"].str.contains(term, case=False, na=False)
        | table_data["StockCode"].str.contains(term, case=False, na=False)
    ]

st.dataframe(
    table_data.sort_values("Revenue", ascending=False),
    use_container_width=True,
    hide_index=True,
    height=390,
    column_config={
        "StockCode": st.column_config.TextColumn("Stock Code"),
        "Description": st.column_config.TextColumn("Product"),
        "UnitsSold": st.column_config.NumberColumn("Units Sold", format="%.0f"),
        "AverageSellingPrice": st.column_config.NumberColumn("Average Price", format="%.2f"),
        "MinimumSellingPrice": st.column_config.NumberColumn("Minimum Price", format="%.2f"),
        "MaximumSellingPrice": st.column_config.NumberColumn("Maximum Price", format="%.2f"),
        "PriceRange": st.column_config.NumberColumn("Observed Price Range", format="%.2f"),
        "Revenue": st.column_config.NumberColumn("Revenue", format="%.2f"),
    }
)

# ==========================================================
# RECENT LIVE TRANSACTIONS AND DOWNLOAD
# ==========================================================
st.markdown('<div class="section-title">🧾 Latest Live Transactions</div>', unsafe_allow_html=True)
recent_columns = ["InvoiceDate", "InvoiceNo", "StockCode", "Description", "Quantity", "UnitPrice", "Revenue"]
if "CustomerID" in filtered.columns:
    recent_columns.insert(2, "CustomerID")
recent = filtered.sort_values("InvoiceDate", ascending=False)[recent_columns].head(30)
st.dataframe(
    recent, use_container_width=True, hide_index=True, height=360,
    column_config={
        "InvoiceDate": st.column_config.DatetimeColumn("Time"),
        "Quantity": st.column_config.NumberColumn("Quantity", format="%.0f"),
        "UnitPrice": st.column_config.NumberColumn("Unit Price", format="%.2f"),
        "Revenue": st.column_config.NumberColumn("Revenue", format="%.2f"),
    }
)

csv_data = table_data.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download Live Product Price Summary",
    data=csv_data,
    file_name="live_product_price_summary.csv",
    mime="text/csv"
)

st.info(
    "Important: The live feed contains transaction prices, quantities and revenue. "
    "It does not contain product cost, profit margin, competitor prices or price elasticity. "
    "Therefore this page reports observed live prices and demand; it does not claim to calculate a true optimal/recommended price or discount."
)

st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#475569;padding:12px;'>"
    "<b>NeuralRetail – AI-Powered Retail Analytics Platform</b><br>"
    "Live Price Analytics Module</div>",
    unsafe_allow_html=True
)
