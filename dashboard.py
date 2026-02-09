import streamlit as st
import pandas as pd
import plotly.express as px
from data_generator import generate_supply_chain_data
from supply_chain_logic import SupplyChainAnalyzer
from forecasting_model import train_forecast_model

# Page Configuration
st.set_page_config(page_title="OptiChain Analytics", layout="wide")

# Title
st.title("🏭 OptiChain: Supply Chain Optimization Dashboard")

# --- DATA LOADING ---
@st.cache_data # Cache for performance
def load_data():
    return generate_supply_chain_data()

df = load_data()
analyzer = SupplyChainAnalyzer(df)

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filter Options")
selected_product = st.sidebar.selectbox("Select Product", df['Product'].unique())

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["📊 Overview & ABC Analysis", "📦 Inventory Optimization (EOQ)", "📈 AI Demand Forecasting"])

# TAB 1: ABC Analysis
with tab1:
    st.header("ABC Analysis (Pareto Principle)")
    abc_df = analyzer.calculate_abc_analysis()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig_abc = px.bar(abc_df, x='Product', y='Total_Revenue', color='ABC_Class',
                         title="Product Classification by Revenue (A-B-C)",
                         labels={'Total_Revenue': 'Total Revenue ($)', 'Product': 'Product Name'},
                         color_discrete_map={'A': '#EF553B', 'B': '#636EFA', 'C': '#00CC96'})
        st.plotly_chart(fig_abc, use_container_width=True)
        
    with col2:
        st.dataframe(abc_df[['Product', 'ABC_Class', 'Revenue_Share']].style.format({'Revenue_Share': "{:.2%}"}))
        st.info("💡 **Class A Items:** Critical items accounting for ~80% of revenue. Requires strict inventory control.")

# TAB 2: EOQ
with tab2:
    st.header("Economic Order Quantity (EOQ)")
    eoq_df = analyzer.calculate_eoq()
    
    # Get stats for the selected product
    prod_stats = eoq_df[eoq_df['Product'] == selected_product].iloc[0]
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Annual Demand", f"{int(prod_stats['Annual_Demand'])} Units")
    col2.metric("Optimal Order Qty (EOQ)", f"{int(prod_stats['EOQ'])} Units", delta_color="normal")
    col3.metric("Ordering Cost (Per Order)", f"${prod_stats['Ordering_Cost']}")
    
    st.success(f"✅ **Optimization Recommendation:** To minimize total costs, you should order **{int(prod_stats['EOQ'])}** units of `{selected_product}` per batch.")
    
    # EOQ Cost Curve Visualization
    order_sizes = list(range(10, 500, 10))
    total_costs = []
    for q in order_sizes:
        ordering_cost = (prod_stats['Annual_Demand'] / q) * prod_stats['Ordering_Cost']
        holding_cost = (q / 2) * prod_stats['Unit_Cost'] * prod_stats['Holding_Cost_Rate']
        total_costs.append(ordering_cost + holding_cost)
        
    fig_eoq = px.line(x=order_sizes, y=total_costs, title=f"Cost Curve for {selected_product}",
                      labels={'x': 'Order Quantity (Q)', 'y': 'Total Cost ($)'})
    fig_eoq.add_vline(x=prod_stats['EOQ'], line_dash="dash", annotation_text="Optimal Point (EOQ)")
    st.plotly_chart(fig_eoq, use_container_width=True)

# TAB 3: Forecasting
with tab3:
    st.header("AI-Powered Demand Forecasting")
    st.write(f"Predicting demand for the next 30 days for `{selected_product}` using Linear Regression:")
    
    forecast_df = train_forecast_model(df, selected_product)
    
    # Merge Past and Future Data for plotting
    past_data = df[df['Product'] == selected_product][['Date', 'Daily_Demand']].tail(60)
    past_data['Type'] = 'Actual'
    forecast_df.rename(columns={'Predicted_Demand': 'Daily_Demand'}, inplace=True)
    forecast_df['Type'] = 'Forecast'
    
    full_chart_df = pd.concat([past_data, forecast_df])
    
    fig_forecast = px.line(full_chart_df, x='Date', y='Daily_Demand', color='Type',
                           title=f"Demand Trend & Forecast for {selected_product}",
                           labels={'Daily_Demand': 'Daily Demand (Units)', 'Date': 'Date'},
                           color_discrete_map={'Actual': 'gray', 'Forecast': 'red'})
    st.plotly_chart(fig_forecast, use_container_width=True)