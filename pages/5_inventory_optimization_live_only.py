import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

from src.utils.helper import apply_dark_chart_style

st.set_page_config(page_title="Live Inventory Analytics", page_icon="📦", layout="wide")

try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=5000, key="live_inventory_refresh")
except ImportError:
    st.warning("Install automatic refresh with: python -m pip install streamlit-autorefresh")

ROOT = Path(__file__).resolve().parent.parent
LIVE_FILE = ROOT / "live_transactions.csv"

st.markdown("""
<style>
.stApp {
 background:radial-gradient(circle at 10% 15%,rgba(37,99,235,.22),transparent 34%),
 radial-gradient(circle at 90% 15%,rgba(168,85,247,.20),transparent 34%),
 radial-gradient(circle at 50% 90%,rgba(16,185,129,.18),transparent 40%),
 linear-gradient(135deg,#eff6ff,#f5f3ff 45%,#fdf2f8 70%,#ecfdf5);
 background-attachment:fixed;
}
.block-container{padding-top:1.4rem;padding-bottom:2rem;max-width:1500px}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#172554,#312e81 55%,#581c87)}
section[data-testid="stSidebar"] *{color:white}
.hero{background:linear-gradient(115deg,#2563eb,#7c3aed,#ec4899);padding:25px 28px;
 border-radius:21px;color:white;box-shadow:0 14px 32px rgba(79,70,229,.24)}
.hero h1{color:white!important;font-size:32px;font-weight:850;margin:0}
.hero p{color:#f8fafc!important;margin:7px 0 0;font-size:15px}
.pill{display:inline-block;background:#dcfce7;color:#166534;border:1px solid #86efac;
 border-radius:999px;padding:6px 12px;font-size:12px;font-weight:800;margin:12px 0}
.section{font-size:23px;font-weight:800;color:#312e81;border-left:6px solid #7c3aed;
 padding-left:12px;margin:24px 0 13px}
.kpi{background:linear-gradient(145deg,#fff 0%,#dbeafe 55%,#f3e8ff 100%);
 border:1px solid #bfdbfe;border-radius:18px;padding:17px;min-height:126px;
 box-shadow:0 9px 24px rgba(37,99,235,.13);margin:5px 0 10px}
.ico{font-size:25px}.lab{font-size:12px;font-weight:800;color:#475569;margin-top:5px}
.val{font-size:26px;font-weight:850;color:#172554;margin-top:5px;overflow-wrap:anywhere}
.note{background:rgba(255,255,255,.86);border:1px solid #c4b5fd;border-radius:14px;
 padding:14px 16px;color:#334155;margin:10px 0 16px}
div[data-testid="stPlotlyChart"]{background:rgba(255,255,255,.9);border:1px solid #ddd6fe;
 border-radius:17px;padding:6px;box-shadow:0 8px 24px rgba(79,70,229,.11)}
div[data-testid="stDataFrame"]{border-radius:15px;overflow:hidden}
</style>
""",unsafe_allow_html=True)

st.markdown("""
<div class="hero"><h1>⚡ Live Inventory Optimization</h1>
<p>Monitor incoming product sales, product movement and demand-based replenishment signals.</p></div>
<span class="pill">● LIVE TRANSACTION FEED · AUTO-REFRESH EVERY 5 SECONDS</span>
""",unsafe_allow_html=True)

st.markdown("""
<div class="note"><b>Data limitation:</b> Your live transaction feed contains sales, quantities and prices,
but it does not contain physical stock-on-hand, supplier lead time or purchase-order data.
This page therefore shows product movement and <b>replenishment attention signals</b>,
not verified stock-out or reorder quantities. Connect inventory stock records to calculate
actual available stock and reorder points.</div>
""",unsafe_allow_html=True)

@st.cache_data(ttl=2,show_spinner=False)
def load_live(path,modified_ns):
    return pd.read_csv(path)

if not LIVE_FILE.exists():
    st.error("live_transactions.csv was not found in the main project folder.")
    st.code("python simulate_live_feed.py")
    st.stop()

try:
    df=load_live(str(LIVE_FILE),LIVE_FILE.stat().st_mtime_ns)
except Exception as exc:
    st.warning(f"Live transaction file is temporarily unavailable: {exc}")
    st.stop()

required={"InvoiceNo","StockCode","Quantity","UnitPrice","InvoiceDate"}
missing=required-set(df.columns)
if missing:
    st.error("Missing required columns: "+", ".join(sorted(missing)))
    st.stop()

df["Quantity"]=pd.to_numeric(df["Quantity"],errors="coerce")
df["UnitPrice"]=pd.to_numeric(df["UnitPrice"],errors="coerce")
df["InvoiceDate"]=pd.to_datetime(df["InvoiceDate"],errors="coerce")
df=df.dropna(subset=["Quantity","UnitPrice","InvoiceDate","StockCode","InvoiceNo"]).copy()
# Sales-only view; returns/cancellations are not treated as sold units.
df=df[(df["Quantity"]>0)&(df["UnitPrice"]>0)].copy()
if df.empty:
    st.info("Waiting for valid positive-quantity sales transactions.")
    st.stop()

df["Revenue"]=df["Quantity"]*df["UnitPrice"]
if "Description" not in df.columns:
    df["Description"]=df["StockCode"].astype(str)
df["Description"]=df["Description"].fillna("Unknown product").astype(str)
df["StockCode"]=df["StockCode"].astype(str)
df=df.sort_values("InvoiceDate")
as_of=df["InvoiceDate"].max()

with st.sidebar:
    st.header("🎛️ Live Inventory Filters")
    search=st.text_input("Search product",placeholder="Product name or stock code")
    movement_filter=st.multiselect(
        "Product movement",
        ["Fast Moving","Medium Moving","Slow Moving"],
        default=["Fast Moving","Medium Moving","Slow Moving"]
    )
    top_n=st.slider("Products to display",5,20,10)

# Aggregate current observed feed by product.
products=(
    df.groupby(["StockCode","Description"],dropna=False)
    .agg(
        QuantitySold=("Quantity","sum"),
        Revenue=("Revenue","sum"),
        Orders=("InvoiceNo","nunique"),
        LastSale=("InvoiceDate","max"),
        UnitPrice=("UnitPrice","last")
    ).reset_index()
)
# Relative movement classification based on quantity sold in this feed.
q75=products["QuantitySold"].quantile(.75)
q25=products["QuantitySold"].quantile(.25)
if products["QuantitySold"].nunique() <= 1:
    products["MovementStatus"]="Medium Moving"
else:
    products["MovementStatus"]="Medium Moving"
    products.loc[products["QuantitySold"]>=q75,"MovementStatus"]="Fast Moving"
    products.loc[products["QuantitySold"]<=q25,"MovementStatus"]="Slow Moving"

# A transparent signal: high observed quantity/revenue indicates review priority,
# not a confirmed stock shortage.
products["ReplenishmentSignal"]="Normal"
if len(products)>1:
    high_demand_cutoff=products["QuantitySold"].quantile(.75)
    products.loc[products["QuantitySold"]>=high_demand_cutoff,"ReplenishmentSignal"]="Review demand"
else:
    products.loc[products["QuantitySold"]>0,"ReplenishmentSignal"]="Review demand"

shown=products.copy()
if search.strip():
    mask=(
        shown["Description"].str.contains(search.strip(),case=False,na=False)
        | shown["StockCode"].str.contains(search.strip(),case=False,na=False)
    )
    shown=shown[mask]
shown=shown[shown["MovementStatus"].isin(movement_filter)]

# KPIs are based on all valid incoming transactions, not sidebar filtered products.
total_products=products["StockCode"].nunique()
fast=int((products["MovementStatus"]=="Fast Moving").sum())
medium=int((products["MovementStatus"]=="Medium Moving").sum())
slow=int((products["MovementStatus"]=="Slow Moving").sum())
review=int((products["ReplenishmentSignal"]=="Review demand").sum())
revenue=float(df["Revenue"].sum())
units=float(df["Quantity"].sum())
orders=int(df["InvoiceNo"].nunique())

st.markdown('<div class="section">📊 Live Inventory Snapshot</div>',unsafe_allow_html=True)
kpis=[
 ("📦","UNIQUE PRODUCTS",f"{total_products:,}"),
 ("🚀","FAST-MOVING PRODUCTS",f"{fast:,}"),
 ("⚡","MEDIUM-MOVING PRODUCTS",f"{medium:,}"),
 ("🐢","SLOW-MOVING PRODUCTS",f"{slow:,}"),
 ("🔎","DEMAND REVIEW SIGNALS",f"{review:,}"),
 ("💰","LIVE SALES REVENUE",f"₹{revenue:,.2f}"),
]
for start in (0,3):
    cols=st.columns(3)
    for col,(icon,label,value) in zip(cols,kpis[start:start+3]):
        with col:
            st.markdown(f'<div class="kpi"><div class="ico">{icon}</div>'
                        f'<div class="lab">{label}</div><div class="val">{value}</div></div>',
                        unsafe_allow_html=True)
st.caption(f"{len(df):,} valid transaction rows · {orders:,} invoices · "
           f"{units:,.0f} units sold · Latest feed event: {as_of:%d %b %Y, %H:%M:%S}")

st.markdown('<div class="section">📊 Product Movement Distribution</div>',unsafe_allow_html=True)
movement_order=["Fast Moving","Medium Moving","Slow Moving"]
movement=products["MovementStatus"].value_counts().reindex(movement_order,fill_value=0).rename_axis("Movement").reset_index(name="Products")
colors={"Fast Moving":"#10b981","Medium Moving":"#f59e0b","Slow Moving":"#ef4444"}
c1,c2=st.columns(2)
with c1:
    fig=px.pie(movement,names="Movement",values="Products",hole=.5,
               color="Movement",color_discrete_map=colors,title="Products by Observed Sales Movement")
    fig.update_traces(textinfo="percent+label",marker=dict(line=dict(color="white",width=3)))
    fig.update_layout(height=390,paper_bgcolor="rgba(255,255,255,.95)",font=dict(color="#1e293b"))
    fig = apply_dark_chart_style(fig)
    st.plotly_chart(fig,use_container_width=True)
with c2:
    fig=px.bar(movement,x="Movement",y="Products",color="Movement",text="Products",
               color_discrete_map=colors,title="Product Count by Movement Category")
    fig.update_layout(height=390,showlegend=False,paper_bgcolor="rgba(255,255,255,.95)",
                      plot_bgcolor="rgba(239,246,255,.92)",font=dict(color="#1e293b"))
    fig = apply_dark_chart_style(fig)
    st.plotly_chart(fig,use_container_width=True)

st.markdown('<div class="section">📈 Live Product Demand Trends</div>',unsafe_allow_html=True)
trend=(
    df.set_index("InvoiceDate").resample("5min")
    .agg(UnitsSold=("Quantity","sum"),Revenue=("Revenue","sum"))
    .reset_index()
)
c1,c2=st.columns(2)
with c1:
    fig=px.line(trend,x="InvoiceDate",y="UnitsSold",markers=True,
                title="Units Sold per 5-Minute Interval")
    fig.update_traces(line=dict(color="#2563eb",width=4),marker=dict(size=8),
                      fill="tozeroy",fillcolor="rgba(37,99,235,.12)")
    fig.update_layout(height=390,paper_bgcolor="rgba(255,255,255,.95)",
                      plot_bgcolor="rgba(239,246,255,.92)",font=dict(color="#1e293b"))
    fig = apply_dark_chart_style(fig)
    st.plotly_chart(fig,use_container_width=True)
with c2:
    fig=px.area(trend,x="InvoiceDate",y="Revenue",title="Live Revenue per 5-Minute Interval")
    fig.update_traces(line=dict(color="#7c3aed",width=3),fillcolor="rgba(124,58,237,.17)")
    fig.update_layout(height=390,paper_bgcolor="rgba(255,255,255,.95)",
                      plot_bgcolor="rgba(245,243,255,.92)",font=dict(color="#1e293b"))
    fig.update_yaxes(tickprefix="₹")
    fig = apply_dark_chart_style(fig)
    st.plotly_chart(fig,use_container_width=True)

st.markdown('<div class="section">🏆 Top Products in the Live Feed</div>',unsafe_allow_html=True)
top=products.sort_values("QuantitySold",ascending=False).head(top_n).sort_values("QuantitySold")
fig=px.bar(top,x="QuantitySold",y="Description",orientation="h",color="MovementStatus",
           color_discrete_map=colors,title=f"Top {top_n} Products by Units Sold",
           hover_data=["StockCode","Revenue","Orders"])
fig.update_layout(height=max(420,top_n*34),paper_bgcolor="rgba(255,255,255,.95)",
                  plot_bgcolor="rgba(239,246,255,.92)",font=dict(color="#1e293b"))
fig = apply_dark_chart_style(fig)
st.plotly_chart(fig,use_container_width=True)

st.markdown('<div class="section">🚨 Products to Review for Replenishment</div>',unsafe_allow_html=True)
review_df=products[products["ReplenishmentSignal"]=="Review demand"].sort_values("QuantitySold",ascending=False)
if review_df.empty:
    st.success("No high-demand product review signals in the current feed.")
else:
    st.info("These products have relatively high observed sales in this feed. Check actual stock-on-hand before reordering.")
    st.dataframe(review_df,use_container_width=True,hide_index=True,height=300)

st.markdown('<div class="section">📋 Live Product Inventory Activity</div>',unsafe_allow_html=True)
st.dataframe(
    shown.sort_values("QuantitySold",ascending=False),
    use_container_width=True,hide_index=True,height=420,
    column_config={
        "QuantitySold":st.column_config.NumberColumn("Units Sold",format="%d"),
        "Revenue":st.column_config.NumberColumn("Sales Revenue",format="₹%.2f"),
        "UnitPrice":st.column_config.NumberColumn("Latest Unit Price",format="₹%.2f"),
        "LastSale":st.column_config.DatetimeColumn("Latest Sale",format="DD MMM YYYY, HH:mm:ss"),
    }
)
st.download_button(
    "⬇️ Download Live Product Movement Report",
    data=shown.to_csv(index=False).encode("utf-8"),
    file_name="live_inventory_product_movement.csv",
    mime="text/csv"
)
st.markdown("---")
st.caption("NeuralRetail · Live product movement and demand monitoring")
