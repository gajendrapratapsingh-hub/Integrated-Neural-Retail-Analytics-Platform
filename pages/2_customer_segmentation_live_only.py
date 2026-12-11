import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.utils.helper import apply_dark_chart_style
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from streamlit_autorefresh import st_autorefresh

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Live Customer Transactions",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# CUSTOM CSS
# ==========================================================

st.markdown(
    """
    <style>

    /* Main dashboard background */
    .stApp {
        background:
            radial-gradient(circle at 10% 20%, rgba(59, 130, 246, 0.20), transparent 35%),
            radial-gradient(circle at 90% 20%, rgba(168, 85, 247, 0.18), transparent 35%),
            radial-gradient(circle at 50% 90%, rgba(236, 72, 153, 0.15), transparent 40%),
            linear-gradient(
                135deg,
                #eff6ff 0%,
                #f5f3ff 35%,
                #fdf2f8 70%,
                #ecfeff 100%
            );
        background-attachment: fixed;
    }

    /* Hide Streamlit default footer */
    footer {
        visibility: hidden;
    }

    /* Main page padding */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #172554 0%,
            #312e81 45%,
            #581c87 100%
        );
        border-right: 1px solid rgba(255,255,255,0.20);
    }

    section[data-testid="stSidebar"] * {
        color: white;
    }

    section[data-testid="stSidebar"] .stMultiSelect div,
    section[data-testid="stSidebar"] .stSelectbox div {
        color: #111827;
    }

    /* Dashboard title */
    .dashboard-header {
        background: linear-gradient(
            120deg,
            #1d4ed8,
            #7c3aed,
            #db2777
        );
        padding: 28px 30px;
        border-radius: 22px;
        color: white;
        box-shadow: 0 15px 35px rgba(79, 70, 229, 0.25);
        margin-bottom: 22px;
    }

    .dashboard-title {
        font-size: 38px;
        font-weight: 800;
        margin: 0;
    }

    .dashboard-subtitle {
        font-size: 17px;
        margin-top: 8px;
        margin-bottom: 0;
        opacity: 0.92;
    }

    /* Section title */
    .section-title {
        font-size: 24px;
        font-weight: 750;
        color: #312e81;
        margin-top: 20px;
        margin-bottom: 12px;
        padding-left: 12px;
        border-left: 6px solid #7c3aed;
    }

    /* Bright live transaction area */
    .live-section-banner {
        background: linear-gradient(115deg, #06b6d4 0%, #2563eb 48%, #7c3aed 100%);
        color: #ffffff;
        padding: 18px 22px;
        border-radius: 18px;
        margin: 22px 0 12px 0;
        box-shadow: 0 12px 30px rgba(37, 99, 235, 0.25);
        border: 1px solid rgba(255,255,255,0.85);
    }
    .live-section-banner h2 {
        color: #ffffff !important;
        font-size: 25px;
        font-weight: 850;
        margin: 0;
    }
    .live-section-banner p {
        color: #eff6ff !important;
        font-size: 14px;
        margin: 6px 0 0 0;
    }
    .live-kpi-card {
        background: linear-gradient(145deg, #ffffff 0%, #e0f2fe 55%, #ede9fe 100%);
        border: 1px solid #bae6fd;
        border-radius: 17px;
        padding: 17px 16px;
        min-height: 112px;
        box-shadow: 0 9px 24px rgba(37, 99, 235, 0.13);
        margin-bottom: 12px;
    }
    .live-kpi-label {
        color: #334155;
        font-size: 13px;
        font-weight: 750;
        letter-spacing: 0.3px;
    }
    .live-kpi-value {
        color: #172554;
        font-size: 26px;
        line-height: 1.35;
        font-weight: 850;
        margin-top: 6px;
    }
    .live-kpi-icon {
        font-size: 23px;
        margin-bottom: 4px;
    }
    .live-status-pill {
        display: inline-block;
        background: #dcfce7;
        color: #166534;
        border: 1px solid #86efac;
        border-radius: 999px;
        padding: 5px 11px;
        font-size: 12px;
        font-weight: 800;
        margin: 4px 0 10px 0;
    }
    div[data-testid="stPlotlyChart"] {
        border: 1px solid rgba(96, 165, 250, 0.35);
        box-shadow: 0 10px 26px rgba(37, 99, 235, 0.12);
    }

    /* KPI card */
    .kpi-card {
        background: rgba(255, 255, 255, 0.82);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        padding: 20px 18px;
        border-radius: 18px;
        border: 1px solid rgba(255,255,255,0.75);
        box-shadow: 0 10px 28px rgba(30, 41, 59, 0.10);
        transition: all 0.25s ease;
        min-height: 135px;
        margin-bottom: 10px;
    }

    .kpi-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 16px 35px rgba(79, 70, 229, 0.20);
    }

    .kpi-icon {
        font-size: 29px;
        margin-bottom: 4px;
    }

    .kpi-label {
        color: #64748b;
        font-size: 14px;
        font-weight: 600;
    }

    .kpi-value {
        color: #111827;
        font-size: 27px;
        font-weight: 800;
        margin-top: 4px;
    }

    .kpi-description {
        color: #7c3aed;
        font-size: 12px;
        font-weight: 600;
        margin-top: 3px;
    }

    /* Insight card */
    .insight-card {
        background: linear-gradient(
            135deg,
            rgba(255,255,255,0.88),
            rgba(245,243,255,0.88)
        );
        padding: 20px;
        border-radius: 17px;
        border: 1px solid rgba(124, 58, 237, 0.16);
        box-shadow: 0 8px 24px rgba(30, 41, 59, 0.08);
        margin-top: 8px;
        margin-bottom: 12px;
    }

    .insight-title {
        color: #5b21b6;
        font-size: 18px;
        font-weight: 750;
        margin-bottom: 8px;
    }

    .insight-text {
        color: #334155;
        font-size: 15px;
        line-height: 1.6;
    }

    /* Buttons */
    .stDownloadButton > button {
        width: 100%;
        background: linear-gradient(
            90deg,
            #2563eb,
            #7c3aed,
            #db2777
        );
        color: white;
        border: none;
        border-radius: 12px;
        padding: 10px 18px;
        font-weight: 650;
        transition: all 0.25s ease;
    }

    .stDownloadButton > button:hover {
        transform: translateY(-2px);
        color: white;
        box-shadow: 0 10px 22px rgba(124, 58, 237, 0.25);
    }

    /* Dataframe container */
    div[data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 8px 24px rgba(30, 41, 59, 0.08);
    }

    /* Plotly chart container */
    div[data-testid="stPlotlyChart"] {
        background: rgba(255,255,255,0.72);
        border-radius: 18px;
        padding: 7px;
        box-shadow: 0 8px 24px rgba(30, 41, 59, 0.08);
        border: 1px solid rgba(255,255,255,0.80);
    }

    /* Horizontal separator */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(
            90deg,
            transparent,
            rgba(124, 58, 237, 0.40),
            transparent
        );
        margin: 24px 0;
    }

    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# DASHBOARD HEADER
# ==========================================================

st.markdown(
    """
    <div class="dashboard-header">
        <p class="dashboard-title">⚡ Live Customer Transaction Dashboard</p>
        <p class="dashboard-subtitle">
            Monitor incoming retail transactions, revenue trends and live customer activity.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# LOAD DATA
# ==========================================================

# ==========================================================
# LIVE TRANSACTION DATA
# ==========================================================

# Refresh this page while the transaction simulator is running.
st_autorefresh(interval=5000, key="customer_segmentation_live_refresh")

@st.cache_data(ttl=2)
def load_live_transactions():
    """Read the latest transaction rows written by the live-feed simulator."""
    return pd.read_csv("live_transactions.csv")

st.markdown(
    """
    <div class="live-section-banner">
        <h2>⚡ Live Customer Activity & RFM</h2>
        <p>Incoming retail transactions, customer activity and updated RFM insights</p>
    </div>
    <span class="live-status-pill">● LIVE FEED · AUTO-REFRESH EVERY 5 SECONDS</span>
    """,
    unsafe_allow_html=True
)
st.caption(
    "This bright live panel uses incoming rows from live_transactions.csv. "
    "Your historical segmentation and existing charts below remain unchanged."
)

live_path = "live_transactions.csv"
if not __import__("os").path.exists(live_path):
    st.info(
        "Live transaction feed is not available yet. Start "
        "`python simulate_live_feed.py` in a separate terminal."
    )
else:
    try:
        live_tx = load_live_transactions()
        required_live = {
            "InvoiceNo", "StockCode", "Quantity", "UnitPrice",
            "InvoiceDate", "CustomerID"
        }
        missing_live = required_live.difference(live_tx.columns)

        if missing_live:
            st.warning(
                "Live feed is missing required columns: "
                + ", ".join(sorted(missing_live))
            )
        elif live_tx.empty:
            st.info("Waiting for the first incoming transaction...")
        else:
            live_tx["Quantity"] = pd.to_numeric(
                live_tx["Quantity"], errors="coerce"
            )
            live_tx["UnitPrice"] = pd.to_numeric(
                live_tx["UnitPrice"], errors="coerce"
            )
            live_tx["InvoiceDate"] = pd.to_datetime(
                live_tx["InvoiceDate"], errors="coerce"
            )
            live_tx["CustomerID"] = live_tx["CustomerID"].astype("string")

            live_tx = live_tx.dropna(
                subset=["Quantity", "UnitPrice", "InvoiceDate", "CustomerID"]
            )
            live_tx = live_tx[
                (live_tx["Quantity"] > 0)
                & (live_tx["UnitPrice"] > 0)
                & (live_tx["CustomerID"].str.strip() != "")
            ].copy()
            live_tx["Revenue"] = live_tx["Quantity"] * live_tx["UnitPrice"]

            if live_tx.empty:
                st.info("No valid customer transactions have arrived yet.")
            else:
                snapshot_time = live_tx["InvoiceDate"].max()
                live_rfm = (
                    live_tx.groupby("CustomerID")
                    .agg(
                        Recency=("InvoiceDate", lambda x: (
                            snapshot_time - x.max()
                        ).total_seconds() / 86400),
                        Frequency=("InvoiceNo", "nunique"),
                        Monetary=("Revenue", "sum"),
                        Orders=("InvoiceNo", "nunique"),
                        Items=("Quantity", "sum")
                    )
                    .reset_index()
                )

                live_kpis = st.columns(4)
                live_kpi_values = [
                    ("👥", "LIVE CUSTOMERS", f"{len(live_rfm):,}"),
                    ("💰", "LIVE REVENUE", f"₹{live_tx['Revenue'].sum():,.2f}"),
                    ("🧾", "LIVE ORDERS", f"{live_tx['InvoiceNo'].nunique():,}"),
                    ("📦", "LIVE ITEMS SOLD", f"{live_tx['Quantity'].sum():,.0f}"),
                ]
                for metric_col, (metric_icon, metric_label, metric_value) in zip(
                    live_kpis, live_kpi_values
                ):
                    with metric_col:
                        st.markdown(
                            f"""
                            <div class="live-kpi-card">
                                <div class="live-kpi-icon">{metric_icon}</div>
                                <div class="live-kpi-label">{metric_label}</div>
                                <div class="live-kpi-value">{metric_value}</div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                # Incoming transactions are grouped by minute to show the live trend.
                live_trend = (
                    live_tx.set_index("InvoiceDate")
                    .resample("1min")["Revenue"]
                    .sum()
                    .reset_index()
                )
                trend_col, segment_col = st.columns(2)
                with trend_col:
                    live_revenue_chart = px.line(
                        live_trend,
                        x="InvoiceDate",
                        y="Revenue",
                        markers=True,
                        title="Live Revenue by Minute",
                        labels={"InvoiceDate": "Transaction Time", "Revenue": "Revenue (₹)"}
                    )
                    live_revenue_chart.update_traces(
                        line=dict(color="#2563eb", width=4),
                        marker=dict(color="#ec4899", size=9),
                        fill="tozeroy",
                        fillcolor="rgba(37, 99, 235, 0.12)"
                    )
                    live_revenue_chart.update_layout(
                        height=390,
                        paper_bgcolor="rgba(255,255,255,0.96)",
                        plot_bgcolor="rgba(239,246,255,0.92)",
                        title_font=dict(color="#172554", size=18),
                        font=dict(color="#1e293b"),
                        margin=dict(t=65, l=35, r=25, b=40),
                        xaxis=dict(showgrid=True, gridcolor="rgba(59,130,246,0.12)"),
                        yaxis=dict(showgrid=True, gridcolor="rgba(59,130,246,0.12)")
                    )
                    live_revenue_chart = apply_dark_chart_style(live_revenue_chart)
                    st.plotly_chart(live_revenue_chart, use_container_width=True)

                with segment_col:
                    if len(live_rfm) >= 3:
                        # Clusters are recalculated on the currently received feed.
                        # Labels are temporary live-feed groups, not the saved historical model labels.
                        feature_cols = ["Recency", "Frequency", "Monetary"]
                        features = live_rfm[feature_cols].replace(
                            [float("inf"), float("-inf")], pd.NA
                        ).fillna(0)
                        scaled_features = StandardScaler().fit_transform(features)
                        n_clusters = min(3, len(live_rfm))
                        live_model = KMeans(
                            n_clusters=n_clusters, random_state=42, n_init=10
                        )
                        live_rfm["Live Segment"] = (
                            "Live Segment "
                            + (live_model.fit_predict(scaled_features) + 1).astype(str)
                        )
                        live_segment_counts = (
                            live_rfm["Live Segment"].value_counts()
                            .rename_axis("Live Segment")
                            .reset_index(name="Customers")
                        )
                        live_segment_chart = px.pie(
                            live_segment_counts,
                            names="Live Segment",
                            values="Customers",
                            hole=0.45,
                            title="Live Customer Segment Distribution"
                        )
                        live_segment_chart.update_layout(
                            height=390,
                            paper_bgcolor="rgba(255,255,255,0.96)",
                            plot_bgcolor="rgba(239,246,255,0.92)",
                            title_font=dict(color="#172554", size=18),
                            font=dict(color="#1e293b"),
                            margin=dict(t=65, l=25, r=25, b=35),
                            legend_title_text="Customer group"
                        )
                        live_segment_chart.update_traces(
                            marker=dict(
                                line=dict(color="#ffffff", width=3)
                            ),
                            textposition="inside",
                            textinfo="percent+label"
                        )
                        live_segment_chart = apply_dark_chart_style(live_segment_chart)
                        st.plotly_chart(
                            live_segment_chart, use_container_width=True
                        )
                    else:
                        st.info(
                            "Live segmentation chart will appear after at least "
                            "three distinct customers have transactions."
                        )

                st.markdown(
                    '<div class="section-title">✨ Latest Live Customer RFM</div>',
                    unsafe_allow_html=True
                )
                st.dataframe(
                    live_rfm.sort_values("Monetary", ascending=False),
                    use_container_width=True,
                    hide_index=True
                )
                st.markdown(
                    '<div class="section-title">🧾 Latest Incoming Transactions</div>',
                    unsafe_allow_html=True
                )
                latest_transactions = live_tx.sort_values(
                    "InvoiceDate", ascending=False
                ).head(20).copy()
                latest_transactions["Revenue"] = (
                    latest_transactions["Quantity"] * latest_transactions["UnitPrice"]
                )
                st.dataframe(
                    latest_transactions[
                        [
                            "InvoiceDate", "InvoiceNo", "CustomerID",
                            "StockCode", "Quantity", "UnitPrice", "Revenue"
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "InvoiceDate": st.column_config.DatetimeColumn(
                            "Transaction Time", format="YYYY-MM-DD HH:mm:ss"
                        ),
                        "UnitPrice": st.column_config.NumberColumn(
                            "Unit Price", format="₹%.2f"
                        ),
                        "Revenue": st.column_config.NumberColumn(
                            "Revenue", format="₹%.2f"
                        )
                    }
                )

                st.caption(
                    "Live RFM definitions: Recency = days since the latest received "
                    "transaction; Frequency = distinct invoices in the live feed; "
                    "Monetary = total value in the live feed. Live segment labels "
                    "are recalculated from currently received demo transactions."
                )
    except Exception as live_error:
        st.warning(
            "The live transaction file may be updating while it is being read. "
            "The page will retry on its next refresh. Details: "
            + str(live_error)
        )