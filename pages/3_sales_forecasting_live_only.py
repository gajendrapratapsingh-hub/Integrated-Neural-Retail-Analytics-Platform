import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import numpy as np
from src.utils.helper import apply_dark_chart_style

try:
    from streamlit_autorefresh import st_autorefresh
except ImportError:
    st_autorefresh = None

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Live Sales Forecasting",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

if st_autorefresh is not None:
    st_autorefresh(interval=5000, key="sales_live_refresh")
else:
    st.warning(
        "Automatic refresh package is missing. Install it with: "
        "python -m pip install streamlit-autorefresh"
    )

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LIVE_DATA_PATH = PROJECT_ROOT / "live_transactions.csv"

# ==========================================================
# BRIGHT LIVE DASHBOARD STYLING
# ==========================================================

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(circle at 8% 12%, rgba(6, 182, 212, .22), transparent 32%),
            radial-gradient(circle at 92% 15%, rgba(124, 58, 237, .20), transparent 34%),
            radial-gradient(circle at 50% 95%, rgba(16, 185, 129, .16), transparent 38%),
            linear-gradient(135deg, #ecfeff 0%, #eff6ff 42%, #f5f3ff 72%, #ecfdf5 100%);
        background-attachment: fixed;
    }
    footer { visibility: hidden; }
    .block-container {
        padding-top: 1.35rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #0c4a6e 48%, #312e81 100%);
    }
    section[data-testid="stSidebar"] * { color: white; }
    .live-header {
        background: linear-gradient(115deg, #0891b2 0%, #2563eb 48%, #7c3aed 100%);
        color: white;
        padding: 23px 26px;
        border-radius: 20px;
        margin-bottom: 15px;
        box-shadow: 0 13px 32px rgba(37, 99, 235, .25);
    }
    .live-header h1 {
        color: white !important;
        font-size: 32px;
        font-weight: 850;
        margin: 0;
    }
    .live-header p {
        color: #eff6ff !important;
        margin: 7px 0 0 0;
        font-size: 15px;
    }
    .live-pill {
        display: inline-block;
        background: #dcfce7;
        color: #166534;
        border: 1px solid #86efac;
        border-radius: 999px;
        padding: 6px 12px;
        font-size: 12px;
        font-weight: 800;
        margin: 3px 0 14px 0;
    }
    .live-kpi {
        background: linear-gradient(145deg, #ffffff 0%, #e0f2fe 55%, #ede9fe 100%);
        border: 1px solid #bae6fd;
        border-radius: 17px;
        padding: 16px;
        min-height: 125px;
        box-shadow: 0 9px 24px rgba(37, 99, 235, .13);
        margin-bottom: 12px;
    }
    .live-kpi-icon { font-size: 23px; }
    .live-kpi-label {
        color: #334155;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: .35px;
        margin-top: 4px;
    }
    .live-kpi-value {
        color: #172554;
        font-size: 25px;
        font-weight: 850;
        margin-top: 5px;
        overflow-wrap: anywhere;
    }
    .live-section-title {
        color: #1e3a8a;
        font-size: 23px;
        font-weight: 800;
        margin: 22px 0 10px 0;
        padding-left: 11px;
        border-left: 6px solid #06b6d4;
    }
    .live-note {
        background: linear-gradient(120deg, #eff6ff, #f5f3ff);
        border: 1px solid #bfdbfe;
        border-radius: 14px;
        padding: 13px 16px;
        color: #334155;
        margin: 10px 0 16px 0;
    }
    div[data-testid="stPlotlyChart"] {
        background: rgba(255,255,255,.88);
        border: 1px solid rgba(96,165,250,.35);
        border-radius: 17px;
        padding: 6px;
        box-shadow: 0 9px 24px rgba(37,99,235,.11);
    }
    div[data-testid="stDataFrame"] {
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 8px 22px rgba(15,23,42,.08);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# HEADER
# ==========================================================

st.markdown(
    """
    <div class="live-header">
        <h1>⚡ Live Sales Forecasting</h1>
        <p>Monitor incoming retail transactions, visualize sales movement
        and estimate the near-term sales trend.</p>
    </div>
    <span class="live-pill">● LIVE TRANSACTION FEED · AUTO-REFRESH EVERY 5 SECONDS</span>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# LOAD LIVE TRANSACTIONS
# ==========================================================

@st.cache_data(ttl=2)
def load_live_transactions(file_path: str) -> pd.DataFrame:
    return pd.read_csv(file_path)

if not LIVE_DATA_PATH.exists():
    st.warning(
        "Live transaction file was not found. Start the simulator in a "
        "separate terminal using: python simulate_live_feed.py"
    )
    st.stop()

try:
    live = load_live_transactions(str(LIVE_DATA_PATH))
except Exception as error:
    st.error(f"Unable to read the live transaction file: {error}")
    st.info(
        "If the simulator is currently writing the file, wait a moment "
        "for the next automatic refresh."
    )
    st.stop()

required_columns = {"InvoiceNo", "Quantity", "UnitPrice", "InvoiceDate"}
missing = required_columns.difference(live.columns)
if missing:
    st.error("Missing required live-data columns: " + ", ".join(sorted(missing)))
    st.stop()

if live.empty:
    st.info("The live feed has started, but no transaction rows have arrived yet.")
    st.stop()

# ==========================================================
# CLEAN AND PREPARE LIVE TRANSACTIONS
# ==========================================================

live["Quantity"] = pd.to_numeric(live["Quantity"], errors="coerce")
live["UnitPrice"] = pd.to_numeric(live["UnitPrice"], errors="coerce")
live["InvoiceDate"] = pd.to_datetime(live["InvoiceDate"], errors="coerce")

live = live.dropna(
    subset=["Quantity", "UnitPrice", "InvoiceDate", "InvoiceNo"]
).copy()

# Positive sales only. Negative quantities are commonly returns/cancellations.
live = live[
    (live["Quantity"] > 0) &
    (live["UnitPrice"] > 0)
].copy()

if live.empty:
    st.warning("No valid positive-quantity sales are available in the live feed yet.")
    st.stop()

live["Revenue"] = live["Quantity"] * live["UnitPrice"]
live = live.sort_values("InvoiceDate").reset_index(drop=True)

# ==========================================================
# LIVE KPI CALCULATIONS
# ==========================================================

total_revenue = live["Revenue"].sum()
total_orders = live["InvoiceNo"].nunique()
items_sold = live["Quantity"].sum()
average_order_value = (
    total_revenue / total_orders if total_orders else 0
)
unique_customers = (
    live["CustomerID"].nunique()
    if "CustomerID" in live.columns else 0
)
transaction_count = len(live)

st.markdown(
    '<div class="live-section-title">📊 Live Sales Snapshot</div>',
    unsafe_allow_html=True
)

kpi_data = [
    ("💰", "LIVE REVENUE", f"₹{total_revenue:,.2f}"),
    ("🧾", "LIVE ORDERS", f"{total_orders:,}"),
    ("🛒", "ITEMS SOLD", f"{items_sold:,.0f}"),
    ("📈", "AVERAGE ORDER VALUE", f"₹{average_order_value:,.2f}"),
    ("👥", "UNIQUE CUSTOMERS", f"{unique_customers:,}"),
    ("⚡", "TRANSACTION ROWS", f"{transaction_count:,}")
]

# Render two rows of three bright KPI cards.
for row_start in (0, 3):
    cols = st.columns(3)
    for col, item in zip(cols, kpi_data[row_start:row_start + 3]):
        icon, label, value = item
        with col:
            st.markdown(
                f"""
                <div class="live-kpi">
                    <div class="live-kpi-icon">{icon}</div>
                    <div class="live-kpi-label">{label}</div>
                    <div class="live-kpi-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

st.caption(
    f"Transactions received: {transaction_count:,} rows · "
    f"Latest transaction: {live['InvoiceDate'].max().strftime('%d %b %Y, %I:%M:%S %p')}"
)

# ==========================================================
# SALES TREND BY TIME
# ==========================================================

st.markdown(
    '<div class="live-section-title">📈 Live Revenue Trend</div>',
    unsafe_allow_html=True
)

# Five-minute buckets make the trend easier to read as the feed grows.
time_sales = (
    live.set_index("InvoiceDate")
    .resample("5min")
    .agg(
        Revenue=("Revenue", "sum"),
        Orders=("InvoiceNo", "nunique"),
        ItemsSold=("Quantity", "sum")
    )
    .reset_index()
)

time_sales = time_sales[time_sales["Revenue"] > 0].copy()

if not time_sales.empty:
    time_sales["CumulativeRevenue"] = time_sales["Revenue"].cumsum()

    trend_fig = go.Figure()
    trend_fig.add_trace(
        go.Scatter(
            x=time_sales["InvoiceDate"],
            y=time_sales["Revenue"],
            mode="lines+markers",
            name="Sales per 5-minute interval",
            line=dict(color="#2563eb", width=4),
            marker=dict(color="#ec4899", size=8),
            fill="tozeroy",
            fillcolor="rgba(37,99,235,.13)",
            hovertemplate="<b>%{x|%d %b %Y %H:%M}</b><br>Sales: ₹%{y:,.2f}<extra></extra>"
        )
    )
    trend_fig.update_layout(
        height=430,
        title="Revenue Received Over Time (5-minute intervals)",
        title_font=dict(color="#172554", size=19),
        paper_bgcolor="rgba(255,255,255,.96)",
        plot_bgcolor="rgba(239,246,255,.92)",
        font=dict(color="#1e293b"),
        xaxis_title="Transaction time",
        yaxis_title="Revenue (₹)",
        hovermode="x unified",
        margin=dict(t=65, l=45, r=25, b=45)
    )
    trend_fig.update_xaxes(showgrid=True, gridcolor="rgba(59,130,246,.12)")
    trend_fig.update_yaxes(showgrid=True, gridcolor="rgba(59,130,246,.12)", tickprefix="₹")
    trend_fig = apply_dark_chart_style(trend_fig)
    st.plotly_chart(trend_fig, use_container_width=True)

    cumulative_fig = px.area(
        time_sales,
        x="InvoiceDate",
        y="CumulativeRevenue",
        title="Cumulative Live Revenue"
    )
    cumulative_fig.update_traces(
        line=dict(color="#7c3aed", width=3),
        fillcolor="rgba(124,58,237,.18)"
    )
    cumulative_fig.update_layout(
        height=350,
        paper_bgcolor="rgba(255,255,255,.96)",
        plot_bgcolor="rgba(239,246,255,.92)",
        font=dict(color="#1e293b"),
        yaxis_title="Cumulative revenue (₹)",
        xaxis_title="Transaction time",
        margin=dict(t=60, l=45, r=25, b=40)
    )
    cumulative_fig.update_yaxes(tickprefix="₹")
    cumulative_fig = apply_dark_chart_style(cumulative_fig)
    st.plotly_chart(cumulative_fig, use_container_width=True)

# ==========================================================
# SHORT-TERM TREND ESTIMATE
# ==========================================================

st.markdown(
    '<div class="live-section-title">🔮 Near-Term Sales Trend Estimate</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="live-note">
        This is a lightweight trend estimate calculated from the live feed's
        recent 5-minute sales intervals. It is not a claim of a separately
        trained forecasting model. More incoming intervals make the estimate
        more meaningful.
    </div>
    """,
    unsafe_allow_html=True
)

if len(time_sales) >= 3:
    recent = time_sales.tail(12).copy()
    x = np.arange(len(recent), dtype=float)
    y = recent["Revenue"].to_numpy(dtype=float)

    if len(x) >= 3 and np.isfinite(y).all():
        slope, intercept = np.polyfit(x, y, 1)
        future_x = np.arange(len(x), len(x) + 4, dtype=float)
        future_y = np.maximum(0, slope * future_x + intercept)

        interval_minutes = 5
        last_time = recent["InvoiceDate"].max()
        future_times = [
            last_time + pd.Timedelta(minutes=interval_minutes * step)
            for step in range(1, 5)
        ]

        estimate_fig = go.Figure()
        estimate_fig.add_trace(
            go.Scatter(
                x=recent["InvoiceDate"],
                y=recent["Revenue"],
                mode="lines+markers",
                name="Recent observed sales",
                line=dict(color="#0891b2", width=3),
                marker=dict(size=8)
            )
        )
        estimate_fig.add_trace(
            go.Scatter(
                x=future_times,
                y=future_y,
                mode="lines+markers",
                name="Trend estimate",
                line=dict(color="#f97316", width=3, dash="dash"),
                marker=dict(color="#f97316", size=9),
                hovertemplate="<b>%{x|%d %b %H:%M}</b><br>Estimated sales: ₹%{y:,.2f}<extra></extra>"
            )
        )
        estimate_fig.update_layout(
            title="Recent Sales and Next Four 5-minute Trend Estimates",
            height=410,
            paper_bgcolor="rgba(255,255,255,.96)",
            plot_bgcolor="rgba(239,246,255,.92)",
            font=dict(color="#1e293b"),
            xaxis_title="Time",
            yaxis_title="Sales per 5-minute interval (₹)",
            hovermode="x unified",
            margin=dict(t=65, l=45, r=25, b=45)
        )
        estimate_fig.update_yaxes(tickprefix="₹")
        estimate_fig = apply_dark_chart_style(estimate_fig)
        st.plotly_chart(estimate_fig, use_container_width=True)

        trend_label = (
            "increasing" if slope > 0
            else "decreasing" if slope < 0
            else "approximately stable"
        )
        st.info(
            f"Recent 5-minute sales trend is {trend_label}. "
            "Treat the next-interval values as indicative estimates, "
            "not guaranteed future revenue."
        )
    else:
        st.info("Not enough valid live sales intervals to calculate a trend estimate.")
else:
    st.info(
        "Waiting for at least three 5-minute sales intervals before showing "
        "a near-term trend estimate. The live revenue charts are available above."
    )

# ==========================================================
# LIVE PRODUCT SALES BREAKDOWN
# ==========================================================

st.markdown(
    '<div class="live-section-title">🏆 Live Product Sales</div>',
    unsafe_allow_html=True
)

if "Description" in live.columns:
    product_label = "Description"
elif "StockCode" in live.columns:
    product_label = "StockCode"
else:
    product_label = None

if product_label:
    product_sales = (
        live.groupby(product_label, dropna=False)
        .agg(
            QuantitySold=("Quantity", "sum"),
            Revenue=("Revenue", "sum"),
            Orders=("InvoiceNo", "nunique")
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
        .head(10)
    )

    product_col1, product_col2 = st.columns(2)
    with product_col1:
        product_revenue_fig = px.bar(
            product_sales.sort_values("Revenue"),
            x="Revenue",
            y=product_label,
            orientation="h",
            color="Revenue",
            color_continuous_scale="Blues",
            title="Top 10 Products by Live Revenue",
            labels={"Revenue": "Revenue (₹)", product_label: "Product"}
        )
        product_revenue_fig.update_layout(
            height=450,
            paper_bgcolor="rgba(255,255,255,.96)",
            plot_bgcolor="rgba(239,246,255,.92)",
            font=dict(color="#1e293b"),
            coloraxis_showscale=False
        )
        product_revenue_fig.update_xaxes(tickprefix="₹")
        product_revenue_fig = apply_dark_chart_style(product_revenue_fig)
        st.plotly_chart(product_revenue_fig, use_container_width=True)

    with product_col2:
        product_qty_fig = px.bar(
            product_sales.sort_values("QuantitySold"),
            x="QuantitySold",
            y=product_label,
            orientation="h",
            color="QuantitySold",
            color_continuous_scale="Teal",
            title="Top 10 Products by Quantity Sold",
            labels={"QuantitySold": "Quantity sold", product_label: "Product"}
        )
        product_qty_fig.update_layout(
            height=450,
            paper_bgcolor="rgba(255,255,255,.96)",
            plot_bgcolor="rgba(239,246,255,.92)",
            font=dict(color="#1e293b"),
            coloraxis_showscale=False
        )
        product_qty_fig = apply_dark_chart_style(product_qty_fig)
        st.plotly_chart(product_qty_fig, use_container_width=True)

# ==========================================================
# LATEST LIVE TRANSACTIONS
# ==========================================================

st.markdown(
    '<div class="live-section-title">🧾 Latest Live Transactions</div>',
    unsafe_allow_html=True
)

display_columns = [
    column for column in [
        "InvoiceNo", "InvoiceDate", "CustomerID", "StockCode",
        "Description", "Quantity", "UnitPrice", "Revenue", "Country"
    ]
    if column in live.columns
]

latest_transactions = live.sort_values(
    "InvoiceDate", ascending=False
)[display_columns].head(25).copy()

st.dataframe(
    latest_transactions,
    use_container_width=True,
    hide_index=True,
    height=430,
    column_config={
        "InvoiceDate": st.column_config.DatetimeColumn(
            "Transaction Time", format="DD MMM YYYY, HH:mm:ss"
        ),
        "Quantity": st.column_config.NumberColumn("Quantity", format="%d"),
        "UnitPrice": st.column_config.NumberColumn("Unit Price", format="₹%.2f"),
        "Revenue": st.column_config.NumberColumn("Line Revenue", format="₹%.2f")
    }
)

# ==========================================================
# DOWNLOAD LIVE REPORT
# ==========================================================

st.markdown(
    '<div class="live-section-title">⬇️ Download Live Sales Data</div>',
    unsafe_allow_html=True
)

csv_data = live.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Current Live Transactions",
    data=csv_data,
    file_name="neuralretail_live_sales_transactions.csv",
    mime="text/csv"
)

st.markdown("---")
st.markdown(
    """
    <div style="text-align:center;padding:14px;color:#475569;font-size:14px;">
        <b>NeuralRetail – AI-Powered Retail Analytics Platform</b><br>
        Live Sales Monitoring and Near-Term Trend Estimation
    </div>
    """,
    unsafe_allow_html=True
)
