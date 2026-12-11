"""
NeuralRetail AI Retail Analytics Platform
Premium Streamlit Home Application
============================================================
"""

from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit_autorefresh import st_autorefresh


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="NeuralRetail AI Platform",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================================
# PROJECT PATHS
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parent
FEATURED_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "featured_data.csv"
LIVE_DATA_PATH = PROJECT_ROOT / "live_transactions.csv"
LOGO_PATH = PROJECT_ROOT / "images" / "logo.png"
BANNER_PATH = PROJECT_ROOT / "images" / "banner.jpg"

PAGES = {
    "home": "app.py",
    "segmentation": "pages/2_customer_segmentation.py",
    "forecasting": "pages/3_sales_Forecasting.py",
    "churn": "pages/4_Customer_Churn.py",
    "inventory": "pages/5_Inventory_Optimization.py",
    "pricing": "pages/6_Price_Optimization.py",
    "recommendation": "pages/7_Business_Recommendation.py",
}


# ==========================================================
# PROFESSIONAL, MINIMAL DASHBOARD THEME
# ==========================================================

st.markdown(
    """
    <style>
    :root {
        --page-bg: #f4f6f8;
        --surface: #ffffff;
        --surface-soft: #f8fafc;
        --navy: #172b4d;
        --navy-deep: #10213a;
        --accent: #315b8a;
        --text: #1f2937;
        --muted: #64748b;
        --border: #e2e8f0;
        --success: #26734d;
    }

    html { scroll-behavior: smooth; }

    .stApp {
        /* Soft cool-grey canvas keeps the dashboard calm and lets white
           content panels and the navy header stand out naturally. */
        background: #f2f5f9;
        color: var(--text);
    }

    .block-container {
        max-width: 1460px;
        padding-top: 1.7rem;
        padding-bottom: 2.6rem;
    }

    /* Dark, high-contrast sidebar navigation */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div:first-child {
        background: #26364A !important;
        border-right: 1px solid #3B4D63;
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] * {
        color: #F1F5F9;
    }

    [data-testid="stSidebar"] hr {
        border-color: #506176;
    }

    /* Streamlit page links */
    [data-testid="stSidebar"] [data-testid="stPageLink"] a,
    [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] {
        display: flex;
        align-items: center;
        margin: 0.18rem 0;
        padding: 0.66rem 0.82rem;
        border-radius: 8px;
        border: 1px solid transparent;
        font-weight: 600;
        color: #F1F5F9 !important;
        background: transparent !important;
        transition: background 0.18s ease, border-color 0.18s ease;
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"] a:hover,
    [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"]:hover {
        color: #FFFFFF !important;
        background: #354B64 !important;
        border-color: #536B85;
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"],
    [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"][aria-current="page"] {
        color: #FFFFFF !important;
        background: #405875 !important;
        border: 1px solid #6C86A3 !important;
        font-weight: 700;
    }

    [data-testid="stSidebar"] svg {
        color: #DCE7F3 !important;
        fill: currentColor;
    }

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #CBD5E1 !important;
    }

    .hero-container {
        padding: 38px 42px;
        margin-bottom: 25px;
        border-radius: 14px;
        color: #ffffff;
        background:
            linear-gradient(112deg, #10213a 0%, #183553 72%, #244b70 100%);
        border: 1px solid #294764;
        box-shadow: 0 10px 26px rgba(15, 35, 58, 0.13);
    }

    .hero-badge {
        display: inline-block;
        margin-bottom: 13px;
        padding: 5px 10px;
        border-radius: 5px;
        color: #dbeafe;
        background: rgba(255, 255, 255, 0.09);
        border: 1px solid rgba(255, 255, 255, 0.16);
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.8px;
    }

    .hero-title {
        margin: 0;
        color: #ffffff;
        font-size: clamp(32px, 4vw, 46px);
        line-height: 1.15;
        font-weight: 750;
        letter-spacing: -0.8px;
    }

    .hero-highlight { color: #bfdbfe; }

    .hero-subtitle {
        max-width: 900px;
        margin-top: 13px;
        margin-bottom: 0;
        color: #d5deea;
        font-size: 16px;
        line-height: 1.65;
    }

    .section-heading {
        margin-top: 24px;
        margin-bottom: 5px;
        padding: 0;
        color: var(--navy);
        font-size: 23px;
        font-weight: 750;
        letter-spacing: -0.25px;
    }

    .section-description {
        margin: 3px 0 17px;
        color: var(--muted);
        font-size: 14px;
    }

    .kpi-card {
        min-height: 126px;
        padding: 19px 20px;
        border-radius: 10px;
        background: var(--surface);
        border: 1px solid var(--border);
        border-left: 3px solid #6f91b5;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.045);
        transition: box-shadow 0.18s ease, transform 0.18s ease;
    }

    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(15, 23, 42, 0.07);
    }

    .kpi-icon {
        display: none;
    }

    .kpi-label {
        color: var(--muted);
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.55px;
    }

    .kpi-value {
        margin-top: 12px;
        color: var(--navy);
        font-size: 27px;
        font-weight: 750;
        line-height: 1.2;
    }

    .clickable-module-card {
        min-height: 194px;
        padding: 22px;
        border-radius: 10px;
        background: var(--surface);
        border: 1px solid #dbe3ec;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.045);
        transition: border-color 0.18s ease, box-shadow 0.18s ease;
    }

    .clickable-module-card:hover {
        border-color: #9aafc5;
        box-shadow: 0 7px 18px rgba(15, 23, 42, 0.07);
    }

    .module-icon {
        font-size: 25px;
        filter: grayscale(0.75);
    }

    .module-title {
        margin-top: 9px;
        color: var(--navy);
        font-size: 18px;
        font-weight: 700;
    }

    .module-description {
        margin-top: 7px;
        color: var(--muted);
        font-size: 13px;
        line-height: 1.55;
    }

    .module-tag {
        display: inline-block;
        margin-top: 11px;
        padding: 4px 8px;
        border-radius: 5px;
        color: #475569;
        font-size: 11px;
        font-weight: 650;
        background: #f1f5f9;
        border: 1px solid #e2e8f0;
    }

    .main [data-testid="stPageLink"] a,
    section.main [data-testid="stPageLink"] a,
    div[data-testid="stPageLink"] a {
        justify-content: center;
        width: 100%;
        margin-top: 0.12rem;
        margin-bottom: 1.1rem;
        padding: 0.68rem 0.95rem;
        border-radius: 8px;
        color: #ffffff !important;
        font-size: 13px;
        font-weight: 650;
        text-decoration: none;
        background: var(--navy) !important;
        border: 1px solid var(--navy) !important;
        box-shadow: none;
        transition: background 0.18s ease, border-color 0.18s ease;
    }

    .main [data-testid="stPageLink"] a:hover,
    section.main [data-testid="stPageLink"] a:hover,
    div[data-testid="stPageLink"] a:hover {
        color: #ffffff !important;
        background: #29476d !important;
        border-color: #29476d !important;
    }

    .workflow-step {
        min-height: 115px;
        padding: 16px 12px;
        text-align: center;
        border-radius: 9px;
        background: var(--surface);
        border: 1px solid var(--border);
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.03);
    }

    .workflow-number {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 30px;
        height: 30px;
        margin-bottom: 8px;
        border-radius: 50%;
        color: #ffffff;
        font-size: 13px;
        font-weight: 700;
        background: var(--accent);
    }

    .workflow-title {
        color: var(--navy);
        font-size: 13px;
        font-weight: 700;
    }

    .insight-box {
        padding: 22px 24px;
        border-radius: 9px;
        color: #475569;
        line-height: 1.8;
        border: 1px solid var(--border);
        border-left: 3px solid #7895b3;
        background: var(--surface);
        box-shadow: 0 2px 7px rgba(15, 23, 42, 0.03);
    }

    .footer {
        margin-top: 35px;
        padding: 23px;
        border-radius: 10px;
        text-align: center;
        color: #dbe4ef;
        line-height: 1.75;
        background: var(--navy-deep);
        border: 1px solid #243b5b;
        font-size: 13px;
    }

    .footer strong { color: #ffffff; }

    .live-monitor-header {
        padding: 18px 21px;
        margin-top: 10px;
        margin-bottom: 14px;
        border-radius: 10px;
        color: var(--navy);
        background: #ffffff;
        border: 1px solid #dbe3ec;
        border-left: 4px solid var(--accent);
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.045);
    }

    .live-monitor-title {
        margin: 0;
        color: var(--navy);
        font-size: 23px;
        font-weight: 750;
        letter-spacing: -0.25px;
    }

    .live-monitor-subtitle {
        margin: 6px 0 0;
        color: var(--muted);
        font-size: 13px;
        line-height: 1.55;
    }

    .live-pulse {
        display: inline-block;
        width: 8px;
        height: 8px;
        margin-right: 9px;
        border-radius: 50%;
        background: #2f855a;
        vertical-align: 2px;
    }

    .live-kpi-card {
        min-height: 105px;
        padding: 16px;
        border-radius: 9px;
        background: #ffffff;
        border: 1px solid var(--border);
        border-top: 2px solid #8aa6c4;
        box-shadow: 0 2px 7px rgba(15, 23, 42, 0.035);
    }

    .live-kpi-label {
        color: var(--muted);
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.45px;
    }

    .live-kpi-value {
        margin-top: 9px;
        color: var(--navy);
        font-size: clamp(22px, 2.3vw, 29px);
        line-height: 1.2;
        font-weight: 750;
        overflow-wrap: anywhere;
    }

    .live-feed-caption {
        margin: 12px 2px 9px;
        color: var(--muted);
        font-size: 12px;
        font-weight: 600;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 8px;
        overflow: hidden;
    }

    [data-testid="stMetric"] {
        background: #ffffff;
        padding: 12px 14px;
        border: 1px solid var(--border);
        border-radius: 8px;
    }

    @media (max-width: 900px) {
        .hero-container { padding: 28px 24px; }
        .hero-subtitle { font-size: 14px; }
        .section-heading { font-size: 21px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================================
# DATA LOADING
# ==========================================================

@st.cache_data
def load_featured_data(file_path: Path) -> pd.DataFrame:
    """Load processed retail data used by the home page."""
    return pd.read_csv(file_path)


# Refresh the app every 5 seconds while the live transaction simulator is running.
st_autorefresh(interval=5000, key="neuralretail_live_refresh")


@st.cache_data(ttl=2)
def load_live_data(file_path: Path) -> pd.DataFrame:
    """Load the latest rows written by the live transaction simulator."""
    return pd.read_csv(file_path)


featured_data: pd.DataFrame | None = None
data_error: str | None = None

if FEATURED_DATA_PATH.exists():
    try:
        featured_data = load_featured_data(FEATURED_DATA_PATH)
    except Exception as error:
        data_error = str(error)


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def find_first_column(
    dataframe: pd.DataFrame,
    possible_names: list[str],
) -> str | None:
    """Return the first matching column name."""
    for name in possible_names:
        if name in dataframe.columns:
            return name
    return None


def format_currency(value: float) -> str:
    """Format KPI values using the Indian number system."""
    if abs(value) >= 10_000_000:
        return f"₹{value / 10_000_000:,.2f} Cr"

    if abs(value) >= 100_000:
        return f"₹{value / 100_000:,.2f} L"

    return f"₹{value:,.2f}"


def render_kpi(icon: str, label: str, value: str) -> None:
    """Render one KPI card."""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-icon">{icon}</div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_clickable_module(
    page_path: str,
    icon: str,
    title: str,
    description: str,
    tag: str,
) -> None:
    """Render a module card and a working page-navigation link."""
    st.markdown(
        f"""
        <div class="clickable-module-card">
            <div class="module-icon">{icon}</div>
            <div class="module-title">{title}</div>
            <div class="module-description">{description}</div>
            <div class="module-tag">{tag}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.page_link(
        page_path,
        label=f"Open {title}",
        icon="➡️",
        use_container_width=True,
    )


# ==========================================================
# SIDEBAR
# ==========================================================

if LOGO_PATH.exists():
    st.sidebar.image(str(LOGO_PATH), width=145)
else:
    st.sidebar.markdown(
        """
        <div style="
            text-align:center;
            font-size:62px;
            margin-bottom:4px;
        ">
            🛒
        </div>
        """,
        unsafe_allow_html=True,
    )

st.sidebar.title("NeuralRetail AI")
st.sidebar.caption("Intelligent Retail Decision Platform")
st.sidebar.markdown("---")
st.sidebar.markdown("### 📌 Dashboard Modules")

st.sidebar.page_link(PAGES["home"], label="Home", icon="🏠")
st.sidebar.page_link(
    PAGES["segmentation"],
    label="Customer Segmentation",
    icon="👥",
)
st.sidebar.page_link(
    PAGES["forecasting"],
    label="Sales Forecasting",
    icon="📈",
)
st.sidebar.page_link(
    PAGES["churn"],
    label="Customer Churn",
    icon="🔄",
)
st.sidebar.page_link(
    PAGES["inventory"],
    label="Inventory Optimization",
    icon="📦",
)
st.sidebar.page_link(
    PAGES["pricing"],
    label="Price Optimization",
    icon="💰",
)
st.sidebar.page_link(
    PAGES["recommendation"],
    label="Business Recommendation",
    icon="💡",
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🧠 AI Capabilities")

st.sidebar.markdown(
    """
    - Machine Learning
    - Predictive Analytics
    - Customer Intelligence
    - Inventory Intelligence
    - Pricing Analytics
    - Business Recommendations
    """
)

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Technology Stack")

st.sidebar.markdown(
    """
    `Python` · `Streamlit`  
    `Plotly` · `Pandas`  
    `Scikit-learn` · `Power BI`
    """
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "B.Tech CSE — Data Science & Artificial Intelligence"
)


# ==========================================================
# HERO SECTION
# ==========================================================

st.markdown(
    """
    <div class="hero-container">
        <div class="hero-badge">
            AI • MACHINE LEARNING • BUSINESS INTELLIGENCE
        </div>

        <h1 class="hero-title">
            Welcome to
            <span class="hero-highlight">NeuralRetail AI</span>
        </h1>

        <p class="hero-subtitle">
            Transform raw retail transactions into intelligent business
            decisions. Analyse customers, forecast sales, predict churn,
            optimise inventory and pricing, and receive actionable
            AI-powered recommendations from one integrated platform.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ==========================================================
# OPTIONAL BANNER IMAGE
# ==========================================================

if BANNER_PATH.exists():
    st.image(
        str(BANNER_PATH),
        caption="AI-Powered Retail Analytics and Decision Intelligence",
        use_container_width=True,
    )


# ==========================================================
# BUSINESS KPIs
# ==========================================================

st.markdown(
    '<div class="section-heading">📊 Business Snapshot</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        A quick overview calculated from the processed retail dataset.
    </div>
    """,
    unsafe_allow_html=True,
)

if featured_data is not None and not featured_data.empty:

    revenue_column = find_first_column(
        featured_data,
        ["TotalPrice", "Total Revenue", "Revenue"],
    )
    customer_column = find_first_column(
        featured_data,
        ["CustomerID", "Customer ID"],
    )
    product_column = find_first_column(
        featured_data,
        ["StockCode", "ProductID", "Product ID"],
    )
    order_column = find_first_column(
        featured_data,
        ["InvoiceNo", "OrderID", "Order ID"],
    )
    country_column = find_first_column(
        featured_data,
        ["Country", "Region"],
    )

    total_revenue = (
        pd.to_numeric(
            featured_data[revenue_column],
            errors="coerce",
        ).sum()
        if revenue_column
        else 0.0
    )

    total_customers = (
        featured_data[customer_column].nunique()
        if customer_column
        else 0
    )

    total_products = (
        featured_data[product_column].nunique()
        if product_column
        else 0
    )

    total_orders = (
        featured_data[order_column].nunique()
        if order_column
        else len(featured_data)
    )

    total_countries = (
        featured_data[country_column].nunique()
        if country_column
        else 0
    )

    average_order_value = (
        total_revenue / total_orders
        if total_orders
        else 0.0
    )

    kpi_1, kpi_2, kpi_3 = st.columns(3)

    with kpi_1:
        render_kpi("💰", "Total Revenue", format_currency(total_revenue))

    with kpi_2:
        render_kpi("👥", "Total Customers", f"{total_customers:,}")

    with kpi_3:
        render_kpi("🧾", "Total Orders", f"{total_orders:,}")

    st.write("")

    kpi_4, kpi_5, kpi_6 = st.columns(3)

    with kpi_4:
        render_kpi("📦", "Total Products", f"{total_products:,}")

    with kpi_5:
        render_kpi("🌍", "Countries", f"{total_countries:,}")

    with kpi_6:
        render_kpi(
            "📈",
            "Average Order Value",
            format_currency(average_order_value),
        )

else:
    st.warning(
        "The home dashboard is ready, but "
        "`data/processed/featured_data.csv` could not be loaded."
    )

    if data_error:
        with st.expander("View data-loading error"):
            st.code(data_error)


# ==========================================================
# REAL-TIME TRANSACTION MONITOR
# ==========================================================

st.markdown(
    """
    <div class="live-monitor-header">
        <h2 class="live-monitor-title">
            <span class="live-pulse"></span>Live Transaction Monitor
        </h2>
        <p class="live-monitor-subtitle">
            Incoming retail transactions, updated automatically every 5 seconds.
            This live feed is independent of the historical Business Snapshot.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if LIVE_DATA_PATH.exists():
    try:
        live_data = load_live_data(LIVE_DATA_PATH)

        if not live_data.empty:
            # Ensure numeric fields are usable for calculations.
            live_data["Quantity"] = pd.to_numeric(
                live_data["Quantity"], errors="coerce"
            ).fillna(0)
            live_data["UnitPrice"] = pd.to_numeric(
                live_data["UnitPrice"], errors="coerce"
            ).fillna(0)

            live_data["LiveRevenue"] = (
                live_data["Quantity"] * live_data["UnitPrice"]
            )

            live_revenue = live_data["LiveRevenue"].sum()
            live_orders = (
                live_data["InvoiceNo"].nunique()
                if "InvoiceNo" in live_data.columns else len(live_data)
            )
            live_customers = (
                live_data["CustomerID"].nunique()
                if "CustomerID" in live_data.columns else 0
            )
            live_products = (
                live_data["StockCode"].nunique()
                if "StockCode" in live_data.columns else 0
            )

            # High-contrast KPI cards replace the low-contrast default metrics.
            live_kpis = [
                ("💰", "Live Revenue", format_currency(live_revenue)),
                ("🧾", "Live Orders", f"{live_orders:,}"),
                ("👥", "Live Customers", f"{live_customers:,}"),
                ("📦", "Live Products", f"{live_products:,}"),
            ]

            live_cols = st.columns(4)
            for column, (icon, label, value) in zip(live_cols, live_kpis):
                with column:
                    st.markdown(
                        f"""
                        <div class="live-kpi-card">
                            <div class="live-kpi-label">{icon} {label}</div>
                            <div class="live-kpi-value">{value}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            st.markdown(
                f"""
                <div class="live-feed-caption">
                    🟢 LIVE FEED ACTIVE &nbsp;·&nbsp;
                    {len(live_data):,} transaction rows received
                    &nbsp;·&nbsp; Refresh interval: 5 seconds
                </div>
                """,
                unsafe_allow_html=True,
            )

            display_data = live_data.tail(10).drop(
                columns=["LiveRevenue"], errors="ignore"
            )
            st.dataframe(
                display_data,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info(
                "The live feed file exists but has no transactions yet. "
                "Start simulate_live_feed.py to begin."
            )
    except Exception as error:
        st.warning(f"Could not read live transactions: {error}")
else:
    st.info(
        "Live feed is not running yet. Place live_transactions.csv in the "
        "project root by running simulate_live_feed.py."
    )


# ==========================================================
# CLICKABLE MODULE CARDS
# ==========================================================

st.markdown(
    '<div class="section-heading">🚀 Explore AI Modules</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Use the dark, high-contrast buttons to open each analytical module.
    </div>
    """,
    unsafe_allow_html=True,
)

row_1_col_1, row_1_col_2, row_1_col_3 = st.columns(3)

with row_1_col_1:
    render_clickable_module(
        PAGES["segmentation"],
        "👥",
        "Customer Segmentation",
        (
            "Group customers using RFM analysis and K-Means clustering "
            "to identify valuable, loyal and at-risk segments."
        ),
        "RFM + K-Means",
    )

with row_1_col_2:
    render_clickable_module(
        PAGES["forecasting"],
        "📈",
        "Sales Forecasting",
        (
            "Explore predicted future sales and historical trends "
            "for inventory, budgeting and revenue planning."
        ),
        "Predictive Analytics",
    )

with row_1_col_3:
    render_clickable_module(
        PAGES["churn"],
        "🔄",
        "Customer Churn",
        (
            "Find customers who may stop purchasing and support "
            "proactive retention and loyalty campaigns."
        ),
        "Classification",
    )

row_2_col_1, row_2_col_2, row_2_col_3 = st.columns(3)

with row_2_col_1:
    render_clickable_module(
        PAGES["inventory"],
        "📦",
        "Inventory Optimization",
        (
            "Identify fast-, medium- and slow-moving products and "
            "highlight products requiring reorder attention."
        ),
        "Inventory Intelligence",
    )

with row_2_col_2:
    render_clickable_module(
        PAGES["pricing"],
        "💰",
        "Price Optimization",
        (
            "Review current prices, recommended prices, revenue "
            "performance and product discount suggestions."
        ),
        "Pricing Intelligence",
    )

with row_2_col_3:
    render_clickable_module(
        PAGES["recommendation"],
        "💡",
        "Business Recommendation",
        (
            "Convert sales, customer, pricing and inventory analytics "
            "into practical business actions."
        ),
        "Decision Support",
    )


# ==========================================================
# ANALYTICS SHOWCASE
# ==========================================================

st.markdown(
    '<div class="section-heading">🖼️ Analytics Showcase</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Selected visual outputs generated by the machine-learning pipeline.
    </div>
    """,
    unsafe_allow_html=True,
)

showcase_images = [
    ("images/monthly_sales.png", "Monthly Sales Analysis"),
    ("images/customer_segments.png", "Customer Segmentation"),
    ("images/forecast_sales.png", "Sales Forecast"),
]

available_showcase = [
    (PROJECT_ROOT / path, caption)
    for path, caption in showcase_images
    if (PROJECT_ROOT / path).exists()
]

if available_showcase:
    showcase_columns = st.columns(len(available_showcase))

    for column, (image_path, caption) in zip(
        showcase_columns,
        available_showcase,
    ):
        with column:
            st.image(
                str(image_path),
                caption=caption,
                use_container_width=True,
            )
else:
    st.info(
        "Run `python main.py` to generate the analytical images "
        "that will appear in this section."
    )


# ==========================================================
# PROJECT WORKFLOW
# ==========================================================

st.markdown(
    '<div class="section-heading">⚙️ How NeuralRetail Works</div>',
    unsafe_allow_html=True,
)

workflow_columns = st.columns(5)

workflow_data = [
    ("1", "Retail Data", "Transactions and customer activity"),
    ("2", "Data Science", "Cleaning, analysis and feature creation"),
    ("3", "Machine Learning", "Forecasting, clustering and prediction"),
    ("4", "AI Insights", "Pricing, inventory and recommendations"),
    ("5", "Dashboard", "Streamlit and Power BI decision support"),
]

for column, (number, title, description) in zip(
    workflow_columns,
    workflow_data,
):
    with column:
        st.markdown(
            f"""
            <div class="workflow-step">
                <div class="workflow-number">{number}</div>
                <div class="workflow-title">{title}</div>
                <div style="
                    color:#64748b;
                    font-size:13px;
                    margin-top:5px;
                ">
                    {description}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ==========================================================
# AI INSIGHTS
# ==========================================================

st.markdown(
    '<div class="section-heading">🤖 What the Platform Delivers</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="insight-box">
        <strong>NeuralRetail supports retail decision-makers by:</strong>
        <br><br>
        • Identifying valuable customer groups and behavioural patterns.<br>
        • Forecasting future sales for improved planning.<br>
        • Detecting customers who may stop purchasing.<br>
        • Highlighting fast-moving, slow-moving and reorder products.<br>
        • Recommending product prices and promotional discounts.<br>
        • Converting analytics into clear business actions.
    </div>
    """,
    unsafe_allow_html=True,
)


# ==========================================================
# DATA PREVIEW
# ==========================================================

if featured_data is not None and not featured_data.empty:
    with st.expander("📄 View Sample Retail Data"):
        st.dataframe(
            featured_data.head(20),
            use_container_width=True,
            hide_index=True,
        )


# ==========================================================
# FOOTER
# ==========================================================

st.markdown(
    """
    <div class="footer">
        <strong>NeuralRetail AI — Retail Analytics Platform</strong>
        <br>
        <span style="color:#cbd5e1;">Developed by</span>
        <br>
        Gajendra Pratap Singh&nbsp;&nbsp;•&nbsp;&nbsp;Simar Singh Mehta&nbsp;&nbsp;•&nbsp;&nbsp;Palak Gupta
        <br><br>
        B.Tech CSE — Data Science & Artificial Intelligence
        <br>
        Powered by Python • Streamlit • Plotly • Scikit-learn • Power BI
    </div>
    """,
    unsafe_allow_html=True,
)