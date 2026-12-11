import streamlit as st

import pandas as pd

import plotly.express as px

import plotly.graph_objects as go

from src.utils.helper import apply_dark_chart_style

from pathlib import Path

st.set_page_config(page_title="Live Customer Churn Risk", page_icon="🔄", layout="wide")

try:

    from streamlit_autorefresh import st_autorefresh

    st_autorefresh(interval=5000, key="live_churn_refresh")

except ImportError:

    st.warning("Install auto-refresh: python -m pip install streamlit-autorefresh")

    if st.button("Refresh now"):

        st.rerun()

ROOT = Path(__file__).resolve().parent.parent

FILE = ROOT / "live_transactions.csv"

st.markdown("""

<style>

.stApp {

 background: radial-gradient(circle at 10% 12%,rgba(251,113,133,.23),transparent 34%),

 radial-gradient(circle at 90% 18%,rgba(124,58,237,.22),transparent 33%),

 radial-gradient(circle at 55% 90%,rgba(6,182,212,.17),transparent 38%),

 linear-gradient(130deg,#fff1f2,#f5f3ff 50%,#ecfeff);

 background-attachment:fixed;

}

.block-container {max-width:1500px;padding-top:1.5rem}

section[data-testid="stSidebar"] {background:linear-gradient(180deg,#0f172a,#312e81)}

section[data-testid="stSidebar"] * {color:white}

.hero {padding:23px 26px;border-radius:20px;color:white;

 background:linear-gradient(110deg,#e11d48,#7c3aed,#2563eb);

 box-shadow:0 12px 28px rgba(124,58,237,.24)}

.hero h1 {color:white!important;font-size:32px;margin:0;font-weight:850}

.hero p {color:#f8fafc!important;margin:7px 0 0}

.pill {display:inline-block;border-radius:999px;padding:6px 13px;margin:12px 0 6px;

 color:#166534;background:#dcfce7;border:1px solid #86efac;font-weight:800;font-size:12px}

.section {font-size:23px;color:#312e81;font-weight:800;margin:24px 0 12px;

 border-left:6px solid #e11d48;padding-left:12px}

.kpi {border-radius:18px;padding:18px;min-height:128px;margin:5px 0 10px;

 background:linear-gradient(145deg,#fff,#ffe4e6 58%,#ede9fe);

 border:1px solid #fecdd3;box-shadow:0 9px 24px rgba(124,58,237,.12)}

.kpi .ico {font-size:25px}

.kpi .lab {font-size:12px;font-weight:800;letter-spacing:.3px;color:#475569;margin-top:5px}

.kpi .val {font-size:27px;font-weight:850;color:#172554;margin-top:5px}

.note {border:1px solid #c4b5fd;background:rgba(255,255,255,.82);padding:15px;

 border-radius:14px;color:#334155;margin:12px 0}

div[data-testid="stPlotlyChart"] {border-radius:16px;background:rgba(255,255,255,.90);

 border:1px solid #ddd6fe;box-shadow:0 8px 24px rgba(124,58,237,.1)}

</style>

""", unsafe_allow_html=True)

st.markdown("""

<div class="hero"><h1>⚡ Live Customer Churn Risk</h1>

<p>Track customer activity and identify potential inactivity risk from incoming transactions.</p></div>

<span class="pill">● LIVE TRANSACTION FEED · REFRESH EVERY 5 SECONDS</span>

""", unsafe_allow_html=True)

st.markdown("""<div class="note">

<b>Important:</b> This dashboard estimates <b>inactivity risk</b> using customer

purchase recency within the observed live feed. It does <b>not</b> run the

historical churn model or establish that a customer has actually churned.

Customers who have never appeared in the feed cannot be assessed.

</div>""", unsafe_allow_html=True)

with st.sidebar:

    st.header("🎛️ Live Churn Risk Settings")

    threshold = st.slider("Inactivity threshold (minutes)", 5, 240, 30, 5)

    st.caption("High risk: no purchase for at least this many minutes.")

    st.caption("Medium risk: at least half the threshold.")

    st.caption("Customers with no known ID are excluded from customer-level risk.")

@st.cache_data(ttl=2, show_spinner=False)

def read_live(path, modified_ns):

    return pd.read_csv(path)

if not FILE.exists():

    st.error("Cannot find live_transactions.csv in the project root.")

    st.code("python simulate_live_feed.py")

    st.stop()

try:

    live = read_live(str(FILE), FILE.stat().st_mtime_ns)

except Exception as exc:

    st.warning(f"Live feed temporarily unavailable: {exc}")

    st.stop()

required = {"CustomerID", "InvoiceDate", "InvoiceNo", "Quantity", "UnitPrice"}

missing = required - set(live.columns)

if missing:

    st.error("Missing columns: " + ", ".join(sorted(missing)))

    st.stop()

live["InvoiceDate"] = pd.to_datetime(live["InvoiceDate"], errors="coerce")

live["Quantity"] = pd.to_numeric(live["Quantity"], errors="coerce")

live["UnitPrice"] = pd.to_numeric(live["UnitPrice"], errors="coerce")

live["CustomerID"] = (

    live["CustomerID"].astype("string").str.strip()

    .str.replace(r"\.0$", "", regex=True)

)

live = live.dropna(subset=["InvoiceDate","Quantity","UnitPrice","CustomerID","InvoiceNo"])

live = live[

    (live["Quantity"] > 0) & (live["UnitPrice"] > 0)

    & live["CustomerID"].ne("") & live["CustomerID"].ne("nan")

    & live["CustomerID"].ne("<NA>")

].copy()

if live.empty:

    st.info("Waiting for valid transactions with customer IDs.")

    st.stop()

live["Revenue"] = live["Quantity"] * live["UnitPrice"]

live = live.sort_values("InvoiceDate")

# Use latest event timestamp rather than the computer clock; suitable for replayed demo feeds.

as_of = live["InvoiceDate"].max()

customers = (

    live.groupby("CustomerID", as_index=False)

    .agg(

        LastPurchase=("InvoiceDate", "max"),

        FirstPurchase=("InvoiceDate", "min"),

        Orders=("InvoiceNo", "nunique"),

        Items=("Quantity", "sum"),

        Revenue=("Revenue", "sum"),

    )

)

customers["MinutesSincePurchase"] = (

    (as_of - customers["LastPurchase"]).dt.total_seconds() / 60

).clip(lower=0)

customers["RiskStatus"] = "Low"

customers.loc[

    customers["MinutesSincePurchase"] >= threshold / 2, "RiskStatus"

] = "Medium"

customers.loc[

    customers["MinutesSincePurchase"] >= threshold, "RiskStatus"

] = "High"

risk_order = ["Low", "Medium", "High"]

counts = customers["RiskStatus"].value_counts().reindex(risk_order, fill_value=0)

total = len(customers)

high = int(counts["High"])

medium = int(counts["Medium"])

low = int(counts["Low"])

high_rate = high / total * 100 if total else 0

st.markdown('<div class="section">📊 Live Customer Activity Snapshot</div>', unsafe_allow_html=True)

cards = [

    ("👥","OBSERVED CUSTOMERS",f"{total:,}"),

    ("🟢","LOW INACTIVITY RISK",f"{low:,}"),

    ("🟡","MEDIUM INACTIVITY RISK",f"{medium:,}"),

    ("🔴","HIGH INACTIVITY RISK",f"{high:,}"),

    ("📉","HIGH-RISK SHARE",f"{high_rate:.1f}%"),

    ("💰","OBSERVED REVENUE",f"₹{live['Revenue'].sum():,.2f}"),

]

for start in (0,3):

    cols = st.columns(3)

    for col,(icon,label,value) in zip(cols,cards[start:start+3]):

        with col:

            st.markdown(

                f'<div class="kpi"><div class="ico">{icon}</div>'

                f'<div class="lab">{label}</div><div class="val">{value}</div></div>',

                unsafe_allow_html=True

            )

st.caption(f"Latest event in feed: {as_of:%d %b %Y, %H:%M:%S} · "

           f"Analyzed {len(live):,} valid transaction rows.")

st.markdown('<div class="section">📊 Current Live Inactivity Risk Distribution</div>', unsafe_allow_html=True)

risk_df = pd.DataFrame({"Risk":risk_order, "Customers":counts.values})

palette = {"Low":"#10b981","Medium":"#f59e0b","High":"#ef4444"}

c1,c2=st.columns(2)

with c1:

    fig=px.pie(risk_df,names="Risk",values="Customers",hole=.52,

               color="Risk",color_discrete_map=palette,

               title="Observed Customers by Risk Level")

    fig.update_traces(textinfo="percent+label",marker=dict(line=dict(color="white",width=3)))

    fig.update_layout(height=390,paper_bgcolor="rgba(255,255,255,.95)",

                      font=dict(color="#1e293b"))

    fig = apply_dark_chart_style(fig)

    st.plotly_chart(fig,use_container_width=True)

with c2:

    fig=px.bar(risk_df,x="Risk",y="Customers",color="Risk",text="Customers",

               color_discrete_map=palette,title="Number of Customers in Each Risk Level")

    fig.update_layout(height=390,showlegend=False,

                      paper_bgcolor="rgba(255,255,255,.95)",

                      plot_bgcolor="rgba(255,255,255,.95)",font=dict(color="#1e293b"))

    fig = apply_dark_chart_style(fig)

    st.plotly_chart(fig,use_container_width=True)

st.markdown('<div class="section">📈 Live Customer Activity Trends</div>',unsafe_allow_html=True)

# Plot event counts by 5-minute interval. Historical forecast output is not used.

activity = (

    live.set_index("InvoiceDate").resample("5min")

    .agg(Transactions=("InvoiceNo","size"),Revenue=("Revenue","sum"))

    .reset_index()

)

c1,c2=st.columns(2)

with c1:

    fig=px.bar(activity,x="InvoiceDate",y="Transactions",

               title="Incoming Transaction Rows by 5-Minute Interval",

               color_discrete_sequence=["#7c3aed"])

    fig.update_layout(height=390,paper_bgcolor="rgba(255,255,255,.95)",

                      plot_bgcolor="rgba(239,246,255,.92)",xaxis_title="Time")

    fig = apply_dark_chart_style(fig)

    st.plotly_chart(fig,use_container_width=True)

with c2:

    fig=px.area(activity,x="InvoiceDate",y="Revenue",

                title="Observed Revenue by 5-Minute Interval")

    fig.update_traces(line=dict(color="#e11d48",width=3),

                      fillcolor="rgba(225,29,72,.17)")

    fig.update_layout(height=390,paper_bgcolor="rgba(255,255,255,.95)",

                      plot_bgcolor="rgba(255,241,242,.92)",xaxis_title="Time",

                      yaxis_title="Revenue (₹)")

    fig.update_yaxes(tickprefix="₹")

    fig = apply_dark_chart_style(fig)

    st.plotly_chart(fig,use_container_width=True)

st.markdown('<div class="section">🔍 Search a Live Customer</div>',unsafe_allow_html=True)

query=st.text_input("Customer ID",placeholder="Example: 17850")

if query.strip():

    found=customers[customers["CustomerID"]==query.strip()]

    if found.empty:

        st.info("This customer has not appeared in the observed live feed.")

    else:

        risk=found.iloc[0]["RiskStatus"]

        st.info(f"Observed inactivity risk: {risk} (not a confirmed churn prediction)")

        st.dataframe(found,use_container_width=True,hide_index=True)

st.markdown('<div class="section">📋 Live Customer Risk Table</div>',unsafe_allow_html=True)

chosen=st.multiselect("Show risk levels",risk_order,default=risk_order)

view=customers[customers["RiskStatus"].isin(chosen)].copy()

view=view.sort_values(["MinutesSincePurchase","Revenue"],ascending=[False,False])

st.dataframe(

    view,hide_index=True,use_container_width=True,height=430,

    column_config={

        "MinutesSincePurchase":st.column_config.NumberColumn("Minutes Since Last Purchase",format="%.1f"),

        "Revenue":st.column_config.NumberColumn("Revenue",format="₹%.2f"),

        "LastPurchase":st.column_config.DatetimeColumn("Last Purchase",format="DD MMM YYYY, HH:mm:ss"),

        "FirstPurchase":st.column_config.DatetimeColumn("First Purchase",format="DD MMM YYYY, HH:mm:ss"),

    }

)

st.download_button(

    "⬇️ Download Live Customer Risk Report",

    data=view.to_csv(index=False).encode("utf-8"),

    file_name="live_customer_inactivity_risk.csv",

    mime="text/csv"

)

st.markdown("---")

st.caption("NeuralRetail · Live customer activity and heuristic inactivity-risk monitoring")
