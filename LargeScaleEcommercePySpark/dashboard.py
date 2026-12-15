
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# =====================================================
# PAGE CONFIGURATION
# =====================================================

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "outputs"

st.set_page_config(
    page_title="E-Commerce Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CUSTOM STYLING
# =====================================================

st.markdown("""
<style>
    .stApp {
        background-color: #F5F7FB;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    .main-title {
        font-size: 30px;
        font-weight: 750;
        color: #172B4D;
        margin-bottom: 3px;
    }

    .subtitle {
        color: #64748B;
        font-size: 14px;
        margin-bottom: 25px;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #E2E8F0;
        padding: 18px;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #64748B;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #173B68;
        font-weight: 750;
    }

    h2, h3 {
        color: #173B68;
    }

    section[data-testid="stSidebar"] {
        background-color: #EAF0F8;
    }

    .footer {
        text-align: center;
        color: #64748B;
        font-size: 12px;
        padding-top: 20px;
    }
</style>
""", unsafe_allow_html=True)

# =====================================================
# LOAD DATA
# =====================================================

@st.cache_data
def load_data():
    monthly = pd.read_csv(OUTPUT / "monthly_revenue.csv")
    categories = pd.read_csv(OUTPUT / "category_revenue.csv")
    products = pd.read_csv(OUTPUT / "top_products.csv")
    customers = pd.read_csv(OUTPUT / "customer_spending.csv")
    ranked = pd.read_csv(OUTPUT / "ranked_products.csv")

    return monthly, categories, products, customers, ranked


try:
    monthly, categories, products, customers, ranked = load_data()
except Exception as e:
    st.error(f"Could not load analytics data: {e}")
    st.stop()

# =====================================================
# HEADER
# =====================================================

st.markdown(
    '<div class="main-title">E-Commerce Analytics Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Brazilian E-Commerce | Large-Scale Data Analysis using PySpark</div>',
    unsafe_allow_html=True
)

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.title("Dashboard Controls")
st.sidebar.markdown("---")

months = sorted(monthly["order_month"].dropna().unique())

selected_months = st.sidebar.multiselect(
    "Select Order Months",
    options=months,
    default=months
)

category_options = sorted(categories["category"].dropna().unique())

selected_categories = st.sidebar.multiselect(
    "Select Product Categories",
    options=category_options,
    default=category_options
)

st.sidebar.markdown("---")
st.sidebar.caption("Data source: Olist Brazilian E-Commerce Dataset")

# =====================================================
# FILTER DATA
# =====================================================

filtered_monthly = monthly[
    monthly["order_month"].isin(selected_months)
]

filtered_categories = categories[
    categories["category"].isin(selected_categories)
]

filtered_products = products[
    products["category"].isin(selected_categories)
]

filtered_ranked = ranked[
    ranked["category"].isin(selected_categories)
]

# =====================================================
# KPI SECTION
# =====================================================

st.subheader("Business Overview")

total_orders = int(filtered_monthly["total_orders"].sum())
total_revenue = filtered_monthly["monthly_revenue"].sum()
total_customers = customers["customer_id"].nunique()
total_categories = categories["category"].nunique()

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Orders", f"{total_orders:,}")
k2.metric("Total Revenue", f"R$ {total_revenue:,.2f}")
k3.metric("Total Customers", f"{total_customers:,}")
k4.metric("Product Categories", f"{total_categories:,}")

st.markdown("---")

# =====================================================
# MONTHLY SALES ANALYSIS
# =====================================================

st.subheader("Monthly Sales Performance")

if not filtered_monthly.empty:

    col1, col2 = st.columns(2)

    with col1:
        fig = px.line(
            filtered_monthly,
            x="order_month",
            y="monthly_revenue",
            markers=True,
            title="Monthly Revenue Trend",
            labels={
                "order_month": "Order Month",
                "monthly_revenue": "Revenue (BRL)"
            },
            template="plotly_white"
        )

        fig.update_traces(line=dict(width=3))
        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.bar(
            filtered_monthly,
            x="order_month",
            y="total_orders",
            title="Monthly Order Volume",
            labels={
                "order_month": "Order Month",
                "total_orders": "Number of Orders"
            },
            template="plotly_white"
        )

        fig.update_layout(height=380)
        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Select at least one month to display monthly analytics.")

st.markdown("---")

# =====================================================
# CATEGORY ANALYSIS
# =====================================================

st.subheader("Product Category Performance")

if not filtered_categories.empty:

    col1, col2 = st.columns(2)

    with col1:
        top_categories = filtered_categories.nlargest(
            10, "total_revenue"
        ).sort_values("total_revenue")

        fig = px.bar(
            top_categories,
            x="total_revenue",
            y="category",
            orientation="h",
            title="Top 10 Categories by Revenue",
            labels={
                "total_revenue": "Revenue (BRL)",
                "category": "Product Category"
            },
            template="plotly_white"
        )

        fig.update_layout(height=430)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = px.pie(
            filtered_categories,
            names="category",
            values="total_revenue",
            hole=0.5,
            title="Category Revenue Distribution",
            template="plotly_white"
        )

        fig.update_layout(height=430)
        st.plotly_chart(fig, use_container_width=True)

else:
    st.info("Select at least one category to display category analytics.")

st.markdown("---")

# =====================================================
# PRODUCT ANALYSIS
# =====================================================

st.subheader("Product Performance")

if not filtered_products.empty:

    top_products = filtered_products.nlargest(
        10, "total_revenue"
    ).sort_values("total_revenue")

    fig = px.bar(
        top_products,
        x="total_revenue",
        y="product_id",
        orientation="h",
        color="category",
        title="Top 10 Products by Revenue",
        labels={
            "total_revenue": "Revenue (BRL)",
            "product_id": "Product ID",
            "category": "Category"
        },
        template="plotly_white"
    )

    fig.update_layout(height=480)
    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("No product records available for the selected categories.")

with st.expander("View Product Rankings"):
    st.dataframe(
        filtered_ranked,
        use_container_width=True,
        hide_index=True
    )

st.markdown("---")

# =====================================================
# CUSTOMER ANALYSIS
# =====================================================

st.subheader("Customer Insights")

col1, col2 = st.columns(2)

with col1:
    top_customers = customers.nlargest(
        10, "total_spent"
    ).sort_values("total_spent")

    fig = px.bar(
        top_customers,
        x="total_spent",
        y="customer_id",
        orientation="h",
        title="Top 10 Customers by Spending",
        labels={
            "total_spent": "Total Spending (BRL)",
            "customer_id": "Customer ID"
        },
        template="plotly_white"
    )

    fig.update_layout(height=430)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    state_sales = (
        customers.groupby("customer_state", as_index=False)
        ["total_spent"].sum()
        .sort_values("total_spent", ascending=False)
    )

    fig = px.bar(
        state_sales,
        x="customer_state",
        y="total_spent",
        title="Customer Spending by State",
        labels={
            "customer_state": "State",
            "total_spent": "Total Spending (BRL)"
        },
        template="plotly_white"
    )

    fig.update_layout(height=430)
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# =====================================================
# DATA EXPLORER
# =====================================================

st.subheader("Detailed Analytics")

tab1, tab2, tab3, tab4 = st.tabs([
    "Monthly Revenue",
    "Category Revenue",
    "Product Performance",
    "Customer Spending"
])

with tab1:
    st.dataframe(
        filtered_monthly,
        use_container_width=True,
        hide_index=True
    )

with tab2:
    st.dataframe(
        filtered_categories,
        use_container_width=True,
        hide_index=True
    )

with tab3:
    st.dataframe(
        filtered_products,
        use_container_width=True,
        hide_index=True
    )

with tab4:
    st.dataframe(
        customers,
        use_container_width=True,
        hide_index=True
    )

# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    '<div class="footer">'
    'Large-Scale E-Commerce Data Analysis | '
    'Python • PySpark • SQL • Pandas • Plotly • Streamlit'
    '</div>',
    unsafe_allow_html=True
)
