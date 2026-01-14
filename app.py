import streamlit as st
import pandas as pd
import plotly.express as px



# PAGE CONFIGURATION

st.set_page_config(
    page_title="E-Commerce Sales Dashboard",
    layout="wide"
)


# LOAD DATA FUNCTION

@st.cache_data
def load_data():
    df = pd.read_csv("Ecommerce_Sales_Data_2024_2025.csv")
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['Year'] = df['Order Date'].dt.year
    df['Month'] = df['Order Date'].dt.to_period('M').astype(str)
    return df

df = load_data()



# MAIN TITLE AND DESCRIPTION
st.title("📊 E-Commerce Sales Dashboard (2023 - 2025)")
st.write("Analyze sales performance by year, region, product and more.")


# SIDEBAR — FILTER OPTIONS
st.sidebar.header("🎛 Filter Options")

year = st.sidebar.multiselect(
    "Select Year (Required)",
    sorted(df['Year'].unique())
)

region = st.sidebar.multiselect(
    "Select Region (Required)",
    sorted(df['Region'].unique())
)

city = st.sidebar.multiselect(
    "Select City (Optional)",
    sorted(df['City'].unique())
)

category = st.sidebar.multiselect(
    "Select Category (Optional)",
    sorted(df['Category'].unique())
)

payment = st.sidebar.multiselect(
    "Payment Mode (Optional)",
    sorted(df['Payment Mode'].unique())
)

# Date range filter
min_date, max_date = df['Order Date'].min(), df['Order Date'].max()
date_range = st.sidebar.date_input(
    "Order Date Range (Optional)",
    [min_date, max_date]
)

# Action button (disabled until mandatory filters selected)
analyze_btn = st.sidebar.button(
    "Analyze Sales",
    disabled=not (len(year) > 0 and len(region) > 0)
)


# TABS LAYOUT (Overview | Charts | Data)
overview_tab, charts_tab, data_tab = st.tabs([
    "📋 Overview",
    "📈 Charts",
    "📄 Data"
])


# STOP IF BUTTON NOT CLICKED
if not analyze_btn:
    overview_tab.write("🔹 **Select filters & click 'Analyze Sales' to view dashboard**")
    charts_tab.write("🔹 Dashboard will display after analysis.")
    data_tab.write("🔹 Filtered data will appear here.")
    st.stop()


# APPLY FILTERS
filtered_df = df[
    (df['Year'].isin(year)) &
    (df['Region'].isin(region)) &
    (df['Order Date'] >= pd.to_datetime(date_range[0])) &
    (df['Order Date'] <= pd.to_datetime(date_range[1]))
]

if city:
    filtered_df = filtered_df[filtered_df['City'].isin(city)]

if category:
    filtered_df = filtered_df[filtered_df['Category'].isin(category)]

if payment:
    filtered_df = filtered_df[filtered_df['Payment Mode'].isin(payment)]

if filtered_df.empty:
    st.warning("⚠ No data found for selected filters.")
    st.stop()


# OVERVIEW TAB — KPI METRICS
total_sales = filtered_df['Sales'].sum()
total_profit = filtered_df['Profit'].sum()
total_orders = filtered_df['Order ID'].nunique()
avg_order_value = total_sales / total_orders if total_orders else 0

top_category = filtered_df.groupby('Category')['Sales'].sum().idxmax()
top_city = filtered_df.groupby('City')['Sales'].sum().idxmax()

with overview_tab:
    st.subheader("📌 Key Performance Metrics")

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    col1.metric("Total Sales", f"₹{total_sales:,.0f}")
    col2.metric("Total Profit", f"₹{total_profit:,.0f}")
    col3.metric("Total Orders", f"{total_orders:,}")
    col4.metric("Avg Order Value", f"₹{avg_order_value:,.0f}")
    col5.metric("Top Category", top_category)
    col6.metric("Top City", top_city)

    st.markdown("---")
    st.write(
        f"💡 **Insight:** The `{top_category}` category shows strong performance "
        f"especially in `{top_city}` region."
    )


# CHARTS TAB — VISUAL ANALYTICS
with charts_tab:
    st.subheader("📈 Sales Visual Analytics")

    # Line chart: Sales Trend
    sales_trend = (
        filtered_df.groupby('Month')['Sales']
        .sum()
        .reset_index()
    )
    fig1 = px.line(sales_trend, x='Month', y='Sales', title="Sales Trend Over Time")
    st.plotly_chart(fig1, use_container_width=True)

    # Two side-by-side charts
    colA, colB = st.columns(2)

    # Sales by Category
    sales_cat = filtered_df.groupby('Category')['Sales'].sum().reset_index()
    fig2 = px.bar(sales_cat, x='Category', y='Sales', title="Sales by Category")
    colA.plotly_chart(fig2, use_container_width=True)

    # Profit by Category
    profit_cat = filtered_df.groupby('Category')['Profit'].sum().reset_index()
    fig3 = px.bar(profit_cat, x='Category', y='Profit', title="Profit by Category")
    colB.plotly_chart(fig3, use_container_width=True)

    # Sales by City
    sales_city = (
        filtered_df.groupby('City')['Sales']
        .sum()
        .reset_index()
        .sort_values(by="Sales", ascending=False)
    )
    fig4 = px.bar(sales_city, x='City', y='Sales', title="Sales by City")
    st.plotly_chart(fig4, use_container_width=True)

    # Top 10 Best Products
    top_products = (
        filtered_df.groupby('Product Name')['Sales']
        .sum()
        .reset_index()
        .nlargest(10, 'Sales')
    )
    fig5 = px.bar(
        top_products,
        y='Product Name',
        x='Sales',
        orientation='h',
        title="Top 10 Best Selling Products"
    )
    st.plotly_chart(fig5, use_container_width=True)


# DATA TAB — TABLE + EXPORT
with data_tab:
    st.subheader("📄 Filtered Dataset View")
    st.dataframe(filtered_df)

    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name="filtered_data.csv",
        mime="text/csv"
    )
