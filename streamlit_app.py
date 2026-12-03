import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
st.set_page_config(page_title="SkyCity Channel Profitability",layout="wide")
st.title("SkyCity Auckland | Channel-wise Profitability")
st.caption("Interactive analysis of the supplied restaurant dataset")
DATA_FILE = Path(__file__).parent / "SkyCity Auckland Restaurants & Bars.csv"
if not DATA_FILE.exists():
    st.error("Restaurant dataset not found. Please check the project files.")
    st.stop()
d = pd.read_csv(DATA_FILE)
channels={"In-Store":("InStoreRevenue","InStoreOrders","InStoreNetProfit"),
"Uber Eats":("UberEatsRevenue","UberEatsOrders","UberEatsNetProfit"),
"DoorDash":("DoorDashRevenue","DoorDashOrders","DoorDashNetProfit"),
"Self-Delivery":("SelfDeliveryRevenue","SelfDeliveryOrders","SelfDeliveryNetProfit")}
cuisine=st.sidebar.multiselect("Cuisine",sorted(d.CuisineType.unique()),default=sorted(d.CuisineType.unique()))
segment=st.sidebar.multiselect("Segment",sorted(d.Segment.unique()),default=sorted(d.Segment.unique()))
d=d[d.CuisineType.isin(cuisine)&d.Segment.isin(segment)]
if d.empty: st.warning("No rows match the selected filters."); st.stop()
rows=[]
for ch,(r,o,p) in channels.items():
    rows.append({"Channel":ch,"Revenue":d[r].sum(),"Net Profit":d[p].sum(),
    "Orders":d[o].sum(),"Profit / Order":d[p].sum()/d[o].sum(),
    "Margin %":100*d[p].sum()/d[r].sum()})
s=pd.DataFrame(rows)
m1,m2,m3=st.columns(3)
m1.metric("Restaurants",f"{len(d):,}")
m2.metric("Total channel revenue",f"${s.Revenue.sum():,.0f}")
m3.metric("Total channel net profit",f"${s['Net Profit'].sum():,.0f}")
st.subheader("Channel comparison")
metric=st.selectbox("Compare by",["Revenue","Net Profit","Profit / Order","Margin %"])
st.plotly_chart(px.bar(s,x="Channel",y=metric,color="Channel",title=metric),use_container_width=True)
st.dataframe(s,hide_index=True,use_container_width=True)
st.subheader("Cuisine and segment profitability")
dim=st.selectbox("Group by",["CuisineType","Segment","Subregion"])
rows=[]
for k,g in d.groupby(dim):
    for ch,(r,o,p) in channels.items():
        rows.append({dim:k,"Channel":ch,"Margin %":100*g[p].sum()/g[r].sum(),
        "Profit / Order":g[p].sum()/g[o].sum(),"Profit":g[p].sum()})
gdf=pd.DataFrame(rows)
st.plotly_chart(px.density_heatmap(gdf,x="Channel",y=dim,z="Margin %",color_continuous_scale="RdYlGn",
title=f"Weighted margin by {dim}"),use_container_width=True)
st.subheader("What-if analysis")
commission_delta=st.slider("Change aggregator commission (percentage points)",-10,10,0)
delivery_delta=st.slider("Change self-delivery cost per order ($)",-3.0,3.0,0.0,.25)
for ch,rev,profit in [("Uber Eats","UberEatsRevenue","UberEatsNetProfit"),("DoorDash","DoorDashRevenue","DoorDashNetProfit")]:
    revised=d[profit].sum()-(commission_delta/100)*d[rev].sum()
    st.write(f"{ch} revised net profit: **${revised:,.0f}**")
sd=d.SelfDeliveryNetProfit.sum()-delivery_delta*d.SelfDeliveryOrders.sum()
st.write(f"Self-Delivery revised net profit: **${sd:,.0f}**")
st.caption("What-if controls apply a uniform change to the selected filtered dataset. They are scenario calculations, not forecasts.")
