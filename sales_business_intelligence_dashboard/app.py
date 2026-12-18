import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Sales Intelligence | Executive Command Center",
                   page_icon="📊", layout="wide", initial_sidebar_state="expanded")

BG = "#0b1220"
PANEL = "#111c2e"
ACCENT = "#42d6c5"
TEXT = "#e8eef8"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background: radial-gradient(circle at 15% 0%, #172b45 0%, #0b1220 42%, #080e19 100%); color:#e8eef8;}
[data-testid="stSidebar"] {background:#0e1929; border-right:1px solid #23344c;}
h1,h2,h3 {font-family:'Space Grotesk',sans-serif; color:#f3f7ff;}
.hero {padding:22px 26px; border:1px solid #2a405c; border-radius:18px;
background:linear-gradient(115deg,rgba(30,65,94,.78),rgba(15,27,44,.88));
box-shadow:0 15px 40px rgba(0,0,0,.24); margin-bottom:18px;}
.eyebrow {color:#42d6c5; letter-spacing:2px; font-size:11px; font-weight:700;}
.hero h1 {font-size:31px; margin:5px 0 2px;}
.hero p {color:#a9bad0; margin:0;}
.kpi {background:linear-gradient(145deg,#172940,#101b2b); border:1px solid #2a4059;
border-radius:15px; padding:16px 18px; min-height:112px;}
.kpi-label {color:#9fb1c8; font-size:12px; font-weight:600; text-transform:uppercase; letter-spacing:1px;}
.kpi-value {color:#f4f8ff; font-family:'Space Grotesk'; font-size:26px; font-weight:700; margin-top:7px;}
.kpi-note {color:#42d6c5; font-size:11px; margin-top:3px;}
section[data-testid="stMetric"] {background:#142238; border:1px solid #2a4059; padding:12px; border-radius:12px;}
div[data-testid="stPlotlyChart"] {background:rgba(16,28,45,.72); border:1px solid #223750; border-radius:14px; padding:7px;}
hr {border-color:#263a53;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    path = Path(__file__).parent / "data" / "sales_business_data.csv"
    data = pd.read_csv(path, parse_dates=["Order Date"])
    return data

try:
    raw = load_data()
except Exception as e:
    st.error(f"Could not load the dataset: {e}")
    st.info("Keep the data folder and sales_business_data.csv beside app.py.")
    st.stop()

st.sidebar.markdown("## ◈ CONTROL CENTER")
st.sidebar.caption("Filter the business dataset")
min_date, max_date = raw["Order Date"].min().date(), raw["Order Date"].max().date()
date_range = st.sidebar.date_input("Order date range", value=(min_date, max_date),
                                   min_value=min_date, max_value=max_date)
regions = st.sidebar.multiselect("Region", sorted(raw["Region"].unique()), default=sorted(raw["Region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(raw["Category"].unique()), default=sorted(raw["Category"].unique()))
segments = st.sidebar.multiselect("Customer segment", sorted(raw["Segment"].unique()), default=sorted(raw["Segment"].unique()))

data = raw.copy()
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    data = data[(data["Order Date"].dt.date >= date_range[0]) & (data["Order Date"].dt.date <= date_range[1])]
data = data[data["Region"].isin(regions) & data["Category"].isin(categories) & data["Segment"].isin(segments)]

st.markdown("""
<div class="hero">
  <div class="eyebrow">EXECUTIVE ANALYTICS • LIVE BUSINESS VIEW</div>
  <h1>Sales & Business Performance Intelligence</h1>
  <p>One command center for revenue performance, profitability, customer segments and strategic decisions.</p>
</div>
""", unsafe_allow_html=True)

if data.empty:
    st.warning("No transactions match the selected filters. Widen your filters to continue.")
    st.stop()

sales = data["Sales"].sum()
profit = data["Profit"].sum()
orders = data["Order ID"].nunique()
aov = sales / orders if orders else 0
margin = (profit / sales * 100) if sales else 0
customers = data["Customer ID"].nunique()

def money(x):
    return f"₹{x:,.0f}"

k1,k2,k3,k4,k5 = st.columns(5)
for col, label, value, note in [
    (k1,"TOTAL REVENUE",money(sales),"Filtered revenue"),
    (k2,"NET PROFIT",money(profit),f"{margin:.1f}% profit margin"),
    (k3,"ORDERS",f"{orders:,}", "Unique transactions"),
    (k4,"AVG. ORDER VALUE",money(aov),"Revenue per order"),
    (k5,"CUSTOMERS",f"{customers:,}","Unique customers")
]:
    col.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-note">{note}</div></div>', unsafe_allow_html=True)

st.markdown("### Performance overview")
monthly = data.set_index("Order Date").resample("MS").agg(Sales=("Sales","sum"), Profit=("Profit","sum")).reset_index()
c1,c2 = st.columns([1.55,1])
with c1:
    fig = px.area(monthly, x="Order Date", y="Sales", title="Revenue trajectory",
                  color_discrete_sequence=["#42d6c5"])
    fig.update_traces(line_width=3, fillcolor="rgba(66,214,197,.15)")
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=15,r=15,t=55,b=15), height=340, yaxis_title="Revenue (₹)", xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)
with c2:
    cat = data.groupby("Category",as_index=False)["Sales"].sum().sort_values("Sales",ascending=False)
    fig = px.pie(cat, names="Category", values="Sales", hole=.62, title="Revenue mix",
                 color_discrete_sequence=["#42d6c5","#6b8afd","#f5b85c"])
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10,r=10,t=55,b=10), height=340)
    fig.update_traces(textposition="inside", textinfo="percent")
    st.plotly_chart(fig, use_container_width=True)

st.markdown("### 3D business performance explorer")
st.caption("Rotate, zoom and hover over the 3D chart to explore the relationship between sales, profit and order quantity.")
plot_data = data.copy()
plot_data["Order Label"] = plot_data["Order ID"]
fig3 = px.scatter_3d(plot_data, x="Sales", y="Profit", z="Quantity", color="Category",
                     size="Quantity", hover_name="Product",
                     hover_data={"Region":True,"Segment":True,"Order Date":True,"Order Label":True},
                     color_discrete_sequence=["#42d6c5","#6b8afd","#f5b85c"],
                     opacity=.82, title="Revenue × Profitability × Quantity")
fig3.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=620,
                   margin=dict(l=0,r=0,t=55,b=0),
                   scene=dict(bgcolor="rgba(0,0,0,0)",
                              xaxis_title="Sales (₹)", yaxis_title="Profit (₹)", zaxis_title="Units",
                              xaxis=dict(gridcolor="#263a53"),yaxis=dict(gridcolor="#263a53"),zaxis=dict(gridcolor="#263a53")))
st.plotly_chart(fig3, use_container_width=True)

st.markdown("### Where is performance coming from?")
c3,c4 = st.columns(2)
with c3:
    reg = data.groupby("Region",as_index=False).agg(Sales=("Sales","sum"),Profit=("Profit","sum"))
    reg = reg.sort_values("Sales",ascending=True)
    fig = go.Figure()
    fig.add_bar(y=reg["Region"],x=reg["Sales"],name="Revenue",orientation="h",marker_color="#42d6c5")
    fig.add_bar(y=reg["Region"],x=reg["Profit"],name="Profit",orientation="h",marker_color="#6b8afd")
    fig.update_layout(barmode="group",title="Regional revenue and profit",template="plotly_dark",
                      paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",height=360,
                      margin=dict(l=10,r=10,t=55,b=10),xaxis_title="Amount (₹)")
    st.plotly_chart(fig,use_container_width=True)
with c4:
    seg = data.groupby("Segment",as_index=False).agg(Sales=("Sales","sum"),Profit=("Profit","sum"))
    fig = px.bar(seg,x="Segment",y="Sales",color="Profit",title="Customer segment contribution",
                 color_continuous_scale=["#f5b85c","#42d6c5"],hover_data=["Profit"])
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                      height=360,margin=dict(l=10,r=10,t=55,b=10),yaxis_title="Revenue (₹)")
    st.plotly_chart(fig,use_container_width=True)

st.markdown("### Product & transaction intelligence")
p1,p2 = st.columns([1.1,1])
with p1:
    top = data.groupby("Product",as_index=False).agg(Sales=("Sales","sum"),Profit=("Profit","sum"),Units=("Quantity","sum"))
    top = top.sort_values("Sales",ascending=False).head(10)
    fig = px.bar(top.sort_values("Sales"),x="Sales",y="Product",orientation="h",color="Profit",
                 color_continuous_scale=["#f5b85c","#42d6c5"],title="Top 10 products by revenue",
                 hover_data=["Profit","Units"])
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                      height=430,margin=dict(l=10,r=10,t=55,b=10),xaxis_title="Revenue (₹)")
    st.plotly_chart(fig,use_container_width=True)
with p2:
    st.markdown("#### Key business signals")
    best_region = data.groupby("Region")["Sales"].sum().idxmax()
    best_category = data.groupby("Category")["Sales"].sum().idxmax()
    loss_orders = int((data["Profit"] < 0).sum())
    discount_avg = data["Discount"].mean()*100
    st.info(f"**Leading region:** {best_region} — highest revenue in the current selection.")
    st.info(f"**Leading category:** {best_category} — strongest category revenue.")
    st.warning(f"**Loss-making orders:** {loss_orders:,} transactions have negative profit. Review discounting and costs.")
    st.info(f"**Average discount:** {discount_avg:.1f}%. Compare discount levels with profit margin before scaling promotions.")

st.markdown("### Transaction explorer")
search = st.text_input("Search by order, product, city or customer ID")
view = data.copy()
if search:
    mask = view.astype(str).apply(lambda col: col.str.contains(search,case=False,na=False)).any(axis=1)
    view = view[mask]
st.dataframe(view.sort_values("Order Date",ascending=False),use_container_width=True,height=320)
st.download_button("⬇ Download filtered transactions", data=view.to_csv(index=False).encode("utf-8"),
                   file_name="filtered_sales_transactions.csv", mime="text/csv")

st.markdown("---")
st.caption("SALES INTELLIGENCE COMMAND CENTER  •  Demonstration dataset generated for an academic / portfolio project. Replace with verified company data before making real business decisions.")
