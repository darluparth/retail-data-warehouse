"""Streamlit Dashboard for Retail Data Warehouse."""
import sys
from pathlib import Path

# Add project root to Python path so 'src' module can be imported
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine, text
from src.config import Config


# Page configuration
st.set_page_config(
    page_title="Retail Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for KPI cards
st.markdown("""
<style>
.kpi-card {
    background-color: #f0f2f6;
    padding: 1.5rem;
    border-radius: 0.5rem;
    text-align: center;
}
.kpi-value {
    font-size: 2rem;
    font-weight: bold;
    color: #1f77b4;
}
.kpi-label {
    font-size: 1rem;
    color: #666;
}
.rfm-segment {
    padding: 0.5rem 1rem;
    border-radius: 0.25rem;
    font-weight: bold;
    display: inline-block;
    margin: 0.25rem;
}
</style>
""", unsafe_allow_html=True)


# Segment color mapping
SEGMENT_COLORS = {
    'Champions': '#1f77b4',
    'Loyal Customers': '#2ca02c',
    'Potential Loyalists': '#17becf',
    'New Customers': '#9467bd',
    'Promising': '#8c564b',
    'Need Attention': '#e377c2',
    'At Risk': '#ff7f0e',
    'Lost Customers': '#d62728',
    'Others': '#7f7f7f'
}


@st.cache_resource
def get_engine():
    """Create and cache database engine."""
    return create_engine(Config.get_database_url())


@st.cache_data(ttl=300)
def run_query(query: str, params: dict = None) -> pd.DataFrame:
    """Execute a query and return results as DataFrame."""
    engine = get_engine()
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn, params=params)


def build_filter_clause(date_range=None, selected_countries=None, selected_products=None, country_alias='c'):
    """Build WHERE clause and parameters for filters."""
    conditions = []
    params = {}
    
    if date_range and len(date_range) == 2:
        conditions.append("d.full_date BETWEEN :start_date AND :end_date")
        params['start_date'] = date_range[0]
        params['end_date'] = date_range[1]
    
    if selected_countries:
        placeholders = ', '.join([f':country_{i}' for i in range(len(selected_countries))])
        conditions.append(f"{country_alias}.country_name IN ({placeholders})")
        for i, country in enumerate(selected_countries):
            params[f'country_{i}'] = country
    
    if selected_products:
        # Products are in format "STOCKCODE - Description"
        stock_codes = [p.split(' - ')[0] for p in selected_products]
        placeholders = ', '.join([f':product_{i}' for i in range(len(stock_codes))])
        conditions.append(f"p.stock_code IN ({placeholders})")
        for i, code in enumerate(stock_codes):
            params[f'product_{i}'] = code
    
    where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
    return where_clause, params


@st.cache_data(ttl=300)
def get_kpi_data(date_range=None, selected_countries=None, selected_products=None) -> dict:
    """Get KPI metrics with optional filters."""
    where_clause, params = build_filter_clause(date_range, selected_countries, selected_products)
    
    query = f"""
    SELECT 
        COUNT(DISTINCT f.invoice_no) AS total_orders,
        COUNT(DISTINCT f.customer_id) AS total_customers,
        SUM(f.revenue) AS total_revenue,
        SUM(f.quantity) AS total_quantity,
        ROUND(SUM(f.revenue) / NULLIF(COUNT(DISTINCT f.invoice_no), 0), 2) AS avg_order_value
    FROM FactSales f
    JOIN DimDate d ON f.date_id = d.date_id
    JOIN DimCountry c ON f.country_id = c.country_id
    JOIN DimProduct p ON f.product_id = p.product_id
    {where_clause}
    """
    df = run_query(query, params)
    return df.iloc[0].to_dict()


@st.cache_data(ttl=300)
def get_monthly_revenue(date_range=None, selected_countries=None, selected_products=None) -> pd.DataFrame:
    """Get monthly revenue trend with optional filters."""
    where_clause, params = build_filter_clause(date_range, selected_countries, selected_products)
    
    query = f"""
    SELECT 
        d.year,
        d.month,
        d.month_name,
        SUM(f.revenue) AS monthly_revenue,
        COUNT(DISTINCT f.invoice_no) AS order_count
    FROM FactSales f
    JOIN DimDate d ON f.date_id = d.date_id
    JOIN DimCountry c ON f.country_id = c.country_id
    JOIN DimProduct p ON f.product_id = p.product_id
    {where_clause}
    GROUP BY d.year, d.month, d.month_name
    ORDER BY d.year, d.month
    """
    return run_query(query, params)


@st.cache_data(ttl=300)
def get_top_products(limit: int = 10, date_range=None, selected_countries=None, selected_products=None) -> pd.DataFrame:
    """Get top products by revenue with optional filters."""
    where_clause, params = build_filter_clause(date_range, selected_countries, selected_products)
    
    query = f"""
    SELECT 
        p.stock_code,
        p.description,
        SUM(f.revenue) AS total_revenue,
        SUM(f.quantity) AS total_quantity,
        COUNT(DISTINCT f.invoice_no) AS order_count
    FROM FactSales f
    JOIN DimProduct p ON f.product_id = p.product_id
    JOIN DimDate d ON f.date_id = d.date_id
    JOIN DimCountry c ON f.country_id = c.country_id
    {where_clause}
    GROUP BY p.stock_code, p.description
    ORDER BY total_revenue DESC
    LIMIT {limit}
    """
    return run_query(query, params)


@st.cache_data(ttl=300)
def get_country_performance(date_range=None, selected_countries=None, selected_products=None) -> pd.DataFrame:
    """Get sales by country with optional filters."""
    where_clause, params = build_filter_clause(date_range, selected_countries, selected_products)
    
    query = f"""
    SELECT 
        c.country_name,
        COUNT(DISTINCT f.invoice_no) AS order_count,
        COUNT(DISTINCT f.customer_id) AS customer_count,
        SUM(f.revenue) AS total_revenue,
        ROUND(AVG(f.revenue), 2) AS avg_order_value
    FROM FactSales f
    JOIN DimCountry c ON f.country_id = c.country_id
    JOIN DimDate d ON f.date_id = d.date_id
    JOIN DimProduct p ON f.product_id = p.product_id
    {where_clause}
    GROUP BY c.country_name
    ORDER BY total_revenue DESC
    """
    return run_query(query, params)


@st.cache_data(ttl=300)
def get_customer_segments(date_range=None, selected_countries=None, selected_products=None) -> pd.DataFrame:
    """Get repeat vs one-time customer analysis with optional filters."""
    where_clause, params = build_filter_clause(date_range, selected_countries, selected_products, country_alias="co")
    
    query = f"""
    WITH customer_orders AS (
        SELECT 
            c.customer_key,
            COUNT(DISTINCT f.invoice_no) AS order_count,
            SUM(f.revenue) AS total_revenue
        FROM FactSales f
        JOIN DimCustomer c ON f.customer_id = c.customer_id
        JOIN DimDate d ON f.date_id = d.date_id
        JOIN DimCountry co ON f.country_id = co.country_id
        JOIN DimProduct p ON f.product_id = p.product_id
        {where_clause}
        GROUP BY c.customer_key
    )
    SELECT 
        CASE WHEN order_count = 1 THEN 'One-Time' ELSE 'Repeat' END AS customer_type,
        COUNT(*) AS customer_count,
        SUM(total_revenue) AS segment_revenue,
        ROUND(AVG(total_revenue), 2) AS avg_revenue_per_customer,
        ROUND(AVG(order_count), 2) AS avg_orders_per_customer
    FROM customer_orders
    GROUP BY CASE WHEN order_count = 1 THEN 'One-Time' ELSE 'Repeat' END
    """
    return run_query(query, params)


@st.cache_data(ttl=300)
def get_cohort_retention(date_range=None, selected_countries=None, selected_products=None) -> pd.DataFrame:
    """Get cohort retention data with optional filters."""
    where_clause, params = build_filter_clause(date_range, selected_countries, selected_products, country_alias="co")
    
    query = f"""
    WITH customer_first_order AS (
        SELECT 
            c.customer_key,
            DATE_TRUNC('month', MIN(d.full_date))::date AS cohort_month
        FROM FactSales f
        JOIN DimCustomer c ON f.customer_id = c.customer_id
        JOIN DimDate d ON f.date_id = d.date_id
        JOIN DimCountry co ON f.country_id = co.country_id
        JOIN DimProduct p ON f.product_id = p.product_id
        {where_clause}
        GROUP BY c.customer_key
    ),
    customer_monthly_activity AS (
        SELECT 
            cfo.customer_key,
            cfo.cohort_month,
            DATE_TRUNC('month', d.full_date)::date AS activity_month,
            EXTRACT(MONTH FROM AGE(DATE_TRUNC('month', d.full_date), cfo.cohort_month))::int AS month_number
        FROM customer_first_order cfo
        JOIN FactSales f ON f.customer_id = cfo.customer_key
        JOIN DimDate d ON f.date_id = d.date_id
        JOIN DimCountry co ON f.country_id = co.country_id
        JOIN DimProduct p ON f.product_id = p.product_id
        {where_clause}
        GROUP BY cfo.customer_key, cfo.cohort_month, DATE_TRUNC('month', d.full_date)
    ),
    cohort_retention AS (
        SELECT 
            cohort_month,
            month_number,
            COUNT(DISTINCT customer_key) AS active_customers
        FROM customer_monthly_activity
        GROUP BY cohort_month, month_number
    ),
    cohort_sizes AS (
        SELECT 
            cohort_month,
            COUNT(DISTINCT customer_key) AS cohort_size
        FROM customer_first_order
        GROUP BY cohort_month
    )
    SELECT 
        cr.cohort_month,
        cs.cohort_size,
        cr.month_number,
        cr.active_customers,
        ROUND(cr.active_customers * 100.0 / cs.cohort_size, 2) AS retention_pct
    FROM cohort_retention cr
    JOIN cohort_sizes cs ON cr.cohort_month = cs.cohort_month
    WHERE cr.month_number <= 12
    ORDER BY cr.cohort_month, cr.month_number
    """
    return run_query(query, params)


# RFM queries (not typically filtered by date/country/product in same way)
@st.cache_data(ttl=300)
def get_rfm_segment_distribution() -> pd.DataFrame:
    """Get RFM segment distribution."""
    query = """
    SELECT 
        s.segment_name,
        s.segment_description,
        COUNT(r.customer_id) AS customer_count,
        ROUND(COUNT(r.customer_id) * 100.0 / SUM(COUNT(r.customer_id)) OVER (), 2) AS pct_of_customers,
        ROUND(AVG(r.recency_days), 1) AS avg_recency_days,
        ROUND(AVG(r.frequency), 1) AS avg_frequency,
        ROUND(AVG(r.monetary), 2) AS avg_monetary,
        ROUND(SUM(r.monetary), 2) AS total_monetary
    FROM FactRFM r
    JOIN DimRFMSegment s ON r.segment_id = s.segment_id
    GROUP BY s.segment_id, s.segment_name, s.segment_description
    ORDER BY customer_count DESC
    """
    return run_query(query)


@st.cache_data(ttl=300)
def get_rfm_segment_revenue() -> pd.DataFrame:
    """Get RFM segment revenue contribution."""
    query = """
    SELECT 
        s.segment_name,
        COUNT(r.customer_id) AS customer_count,
        ROUND(SUM(r.monetary), 2) AS segment_revenue,
        ROUND(SUM(r.monetary) * 100.0 / SUM(SUM(r.monetary)) OVER (), 2) AS pct_of_total_revenue,
        ROUND(AVG(r.monetary), 2) AS avg_customer_value
    FROM FactRFM r
    JOIN DimRFMSegment s ON r.segment_id = s.segment_id
    GROUP BY s.segment_id, s.segment_name
    ORDER BY segment_revenue DESC
    """
    return run_query(query)


@st.cache_data(ttl=300)
def get_top_rfm_customers() -> pd.DataFrame:
    """Get top customers by RFM score."""
    query = """
    SELECT 
        c.customer_key,
        c.customer_id,
        r.rfm_score,
        s.segment_name,
        r.recency_days,
        r.frequency,
        r.monetary,
        r.recency_score,
        r.frequency_score,
        r.monetary_score
    FROM FactRFM r
    JOIN DimCustomer c ON r.customer_id = c.customer_id
    JOIN DimRFMSegment s ON r.segment_id = s.segment_id
    WHERE r.rfm_score IN ('555', '554', '545', '455')
    ORDER BY r.monetary DESC
    LIMIT 20
    """
    return run_query(query)


@st.cache_data(ttl=300)
def get_at_risk_customers() -> pd.DataFrame:
    """Get at-risk customers (low recency, high value)."""
    query = """
    SELECT 
        c.customer_key,
        c.customer_id,
        r.recency_days,
        r.frequency,
        r.monetary,
        r.rfm_score,
        s.segment_name
    FROM FactRFM r
    JOIN DimCustomer c ON r.customer_id = c.customer_id
    JOIN DimRFMSegment s ON r.segment_id = s.segment_id
    WHERE r.recency_score <= 2 
      AND r.monetary_score >= 4
    ORDER BY r.monetary DESC
    """
    return run_query(query)


@st.cache_data(ttl=300)
def get_new_customers() -> pd.DataFrame:
    """Get new customers (high recency, low frequency)."""
    query = """
    SELECT 
        c.customer_key,
        c.customer_id,
        r.recency_days,
        r.frequency,
        r.monetary,
        r.rfm_score,
        s.segment_name
    FROM FactRFM r
    JOIN DimCustomer c ON r.customer_id = c.customer_id
    JOIN DimRFMSegment s ON r.segment_id = s.segment_id
    WHERE r.recency_score >= 4 
      AND r.frequency_score <= 2
    ORDER BY r.monetary DESC
    """
    return run_query(query)


@st.cache_data(ttl=300)
def get_rfm_heatmap_data() -> pd.DataFrame:
    """Get RFM score distribution for heatmap."""
    query = """
    SELECT 
        recency_score,
        frequency_score,
        monetary_score,
        COUNT(*) AS customer_count,
        ROUND(AVG(monetary), 2) AS avg_monetary
    FROM FactRFM
    GROUP BY recency_score, frequency_score, monetary_score
    ORDER BY recency_score DESC, frequency_score DESC, monetary_score DESC
    """
    return run_query(query)


@st.cache_data(ttl=300)
def get_country_rfm_breakdown() -> pd.DataFrame:
    """Get RFM segment distribution by country."""
    query = """
    SELECT 
        co.country_name,
        s.segment_name,
        COUNT(r.customer_id) AS customer_count,
        ROUND(AVG(r.monetary), 2) AS avg_monetary
    FROM FactRFM r
    JOIN DimCustomer c ON r.customer_id = c.customer_id
    JOIN DimCountry co ON c.country_id = co.country_id
    JOIN DimRFMSegment s ON r.segment_id = s.segment_id
    GROUP BY co.country_name, s.segment_name
    ORDER BY co.country_name, customer_count DESC
    """
    return run_query(query)


@st.cache_data(ttl=300)
def get_date_range() -> tuple:
    """Get min and max dates from FactSales."""
    query = """
    SELECT 
        MIN(d.full_date) AS min_date,
        MAX(d.full_date) AS max_date
    FROM FactSales f
    JOIN DimDate d ON f.date_id = d.date_id
    """
    df = run_query(query)
    return df.iloc[0]['min_date'], df.iloc[0]['max_date']


@st.cache_data(ttl=300)
def get_countries() -> list:
    """Get list of countries."""
    query = "SELECT country_name FROM DimCountry ORDER BY country_name"
    df = run_query(query)
    return df['country_name'].tolist()


@st.cache_data(ttl=300)
def get_products() -> list:
    """Get list of products."""
    query = "SELECT stock_code, description FROM DimProduct ORDER BY description"
    df = run_query(query)
    return [f"{row['stock_code']} - {row['description']}" for _, row in df.iterrows()]


def render_kpi_cards(kpis: dict):
    """Render KPI cards in a row."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">${kpis['total_revenue']:,.0f}</div>
            <div class="kpi-label">Total Revenue</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{kpis['total_orders']:,}</div>
            <div class="kpi-label">Total Orders</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{kpis['total_customers']:,}</div>
            <div class="kpi-label">Total Customers</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">${kpis['avg_order_value']:,.2f}</div>
            <div class="kpi-label">Avg Order Value</div>
        </div>
        """, unsafe_allow_html=True)


def render_monthly_trend(df: pd.DataFrame):
    """Render monthly revenue trend chart."""
    df['period'] = df['year'].astype(str) + '-' + df['month'].astype(str).str.zfill(2)
    df['period_label'] = df['month_name'] + ' ' + df['year'].astype(str)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=df['period_label'],
        y=df['monthly_revenue'],
        name='Revenue',
        marker_color='#1f77b4',
        text=df['monthly_revenue'].apply(lambda x: f'${x:,.0f}'),
        textposition='outside'
    ))
    
    fig.add_trace(go.Scatter(
        x=df['period_label'],
        y=df['order_count'],
        name='Orders',
        yaxis='y2',
        mode='lines+markers',
        line=dict(color='#ff7f0e', width=2),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title='Monthly Revenue & Order Trend',
        xaxis_title='Month',
        yaxis_title='Revenue ($)',
        yaxis2=dict(
            title='Number of Orders',
            overlaying='y',
            side='right'
        ),
        hovermode='x unified',
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_top_products(df: pd.DataFrame):
    """Render top products chart."""
    df['short_desc'] = df['description'].apply(lambda x: x[:40] + '...' if len(x) > 40 else x)
    
    fig = px.bar(
        df.sort_values('total_revenue', ascending=True),
        x='total_revenue',
        y='short_desc',
        orientation='h',
        title='Top 10 Products by Revenue',
        labels={'total_revenue': 'Revenue ($)', 'short_desc': 'Product'},
        color='total_revenue',
        color_continuous_scale='Blues'
    )
    
    fig.update_layout(
        yaxis={'categoryorder': 'total ascending'},
        height=500,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_country_chart(df: pd.DataFrame):
    """Render country performance chart."""
    fig = px.bar(
        df.head(15).sort_values('total_revenue', ascending=True),
        x='total_revenue',
        y='country_name',
        orientation='h',
        title='Top 15 Countries by Revenue',
        labels={'total_revenue': 'Revenue ($)', 'country_name': 'Country'},
        color='total_revenue',
        color_continuous_scale='Greens'
    )
    
    fig.update_layout(
        yaxis={'categoryorder': 'total ascending'},
        height=500,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_customer_insights(segments_df: pd.DataFrame):
    """Render customer insights."""
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.pie(
            segments_df,
            values='customer_count',
            names='customer_type',
            title='Customer Type Distribution',
            color_discrete_sequence=['#1f77b4', '#ff7f0e']
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(
            segments_df,
            x='customer_type',
            y='segment_revenue',
            title='Revenue by Customer Segment',
            labels={'segment_revenue': 'Revenue ($)', 'customer_type': 'Segment'},
            color='customer_type',
            color_discrete_sequence=['#1f77b4', '#ff7f0e'],
            text='segment_revenue'
        )
        fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Segment Metrics")
    display_df = segments_df.copy()
    display_df['segment_revenue'] = display_df['segment_revenue'].apply(lambda x: f'${x:,.2f}')
    display_df['avg_revenue_per_customer'] = display_df['avg_revenue_per_customer'].apply(lambda x: f'${x:,.2f}')
    st.dataframe(display_df, use_container_width=True, hide_index=True)


def render_cohort_heatmap(df: pd.DataFrame):
    """Render cohort retention heatmap."""
    if df.empty:
        st.info("No cohort data available.")
        return
    
    pivot = df.pivot(index='cohort_month', columns='month_number', values='retention_pct')
    
    fig = px.imshow(
        pivot,
        labels=dict(x='Months Since First Purchase', y='Cohort Month', color='Retention %'),
        title='Cohort Retention Heatmap (%)',
        color_continuous_scale='RdYlGn',
        aspect='auto'
    )
    
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)


def render_rfm_segment_overview(dist_df: pd.DataFrame, rev_df: pd.DataFrame):
    """Render RFM segment overview."""
    st.subheader("📊 RFM Segment Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.pie(
            dist_df,
            values='customer_count',
            names='segment_name',
            title='Customer Distribution by RFM Segment',
            color='segment_name',
            color_discrete_map=SEGMENT_COLORS
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(
            rev_df.sort_values('segment_revenue', ascending=True),
            x='segment_revenue',
            y='segment_name',
            orientation='h',
            title='Revenue by RFM Segment',
            labels={'segment_revenue': 'Revenue ($)', 'segment_name': 'Segment'},
            color='segment_name',
            color_discrete_map=SEGMENT_COLORS,
            text='segment_revenue'
        )
        fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Segment Metrics Detail")
    merged = dist_df.merge(rev_df[['segment_name', 'segment_revenue', 'avg_customer_value']], on='segment_name')
    merged = merged.rename(columns={
        'segment_name': 'Segment',
        'segment_description': 'Description',
        'customer_count': 'Customers',
        'pct_of_customers': '% of Customers',
        'avg_recency_days': 'Avg Recency (days)',
        'avg_frequency': 'Avg Frequency',
        'avg_monetary': 'Avg Monetary ($)',
        'total_monetary': 'Total Revenue ($)',
        'segment_revenue': 'Segment Revenue ($)',
        'avg_customer_value': 'Avg Customer Value ($)'
    })
    st.dataframe(merged, use_container_width=True, hide_index=True)


def render_rfm_heatmap(heatmap_df: pd.DataFrame):
    """Render RFM score heatmap."""
    st.subheader("🔥 RFM Score Distribution Heatmap")
    
    pivot_rf = heatmap_df.pivot_table(
        index='recency_score',
        columns='frequency_score',
        values='customer_count',
        aggfunc='sum',
        fill_value=0
    )
    
    fig = px.imshow(
        pivot_rf,
        labels=dict(x='Frequency Score', y='Recency Score', color='Customer Count'),
        title='Customer Count: Recency Score vs Frequency Score',
        color_continuous_scale='Blues',
        aspect='auto',
        text_auto=True
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)
    
    pivot_rm = heatmap_df.pivot_table(
        index='recency_score',
        columns='monetary_score',
        values='avg_monetary',
        aggfunc='mean',
        fill_value=0
    )
    
    fig = px.imshow(
        pivot_rm,
        labels=dict(x='Monetary Score', y='Recency Score', color='Avg Monetary ($)'),
        title='Average Monetary Value: Recency Score vs Monetary Score',
        color_continuous_scale='Greens',
        aspect='auto'
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)


def render_top_customers(top_df: pd.DataFrame):
    """Render top customers by RFM score."""
    st.subheader("⭐ Top Customers (Best RFM Scores)")
    
    display_df = top_df.copy()
    display_df = display_df.rename(columns={
        'customer_key': 'Customer Key',
        'customer_id': 'Customer ID',
        'rfm_score': 'RFM Score',
        'segment_name': 'Segment',
        'recency_days': 'Recency (days)',
        'frequency': 'Frequency',
        'monetary': 'Monetary ($)',
        'recency_score': 'R Score',
        'frequency_score': 'F Score',
        'monetary_score': 'M Score'
    })
    display_df['Monetary ($)'] = display_df['Monetary ($)'].apply(lambda x: f'${x:,.2f}')
    st.dataframe(display_df, use_container_width=True, hide_index=True)


def render_at_risk_customers(at_risk_df: pd.DataFrame):
    """Render at-risk customers."""
    st.subheader("⚠️ Customers At Risk (High Value, Low Recency)")
    
    if at_risk_df.empty:
        st.info("No at-risk customers found.")
        return
    
    display_df = at_risk_df.copy()
    display_df = display_df.rename(columns={
        'customer_key': 'Customer Key',
        'customer_id': 'Customer ID',
        'recency_days': 'Recency (days)',
        'frequency': 'Frequency',
        'monetary': 'Monetary ($)',
        'rfm_score': 'RFM Score',
        'segment_name': 'Segment'
    })
    display_df['Monetary ($)'] = display_df['Monetary ($)'].apply(lambda x: f'${x:,.2f}')
    st.dataframe(display_df, use_container_width=True, hide_index=True)


def render_new_customers(new_df: pd.DataFrame):
    """Render new/promising customers."""
    st.subheader("🌱 New & Promising Customers (High Recency, Low Frequency)")
    
    if new_df.empty:
        st.info("No new customers found.")
        return
    
    display_df = new_df.copy()
    display_df = display_df.rename(columns={
        'customer_key': 'Customer Key',
        'customer_id': 'Customer ID',
        'recency_days': 'Recency (days)',
        'frequency': 'Frequency',
        'monetary': 'Monetary ($)',
        'rfm_score': 'RFM Score',
        'segment_name': 'Segment'
    })
    display_df['Monetary ($)'] = display_df['Monetary ($)'].apply(lambda x: f'${x:,.2f}')
    st.dataframe(display_df, use_container_width=True, hide_index=True)


def render_country_rfm(country_df: pd.DataFrame):
    """Render RFM breakdown by country."""
    st.subheader("🌍 RFM Segment Distribution by Country")
    
    if country_df.empty:
        st.info("No country RFM data available.")
        return
    
    fig = px.bar(
        country_df,
        x='country_name',
        y='customer_count',
        color='segment_name',
        title='RFM Segments by Country',
        labels={'customer_count': 'Customer Count', 'country_name': 'Country', 'segment_name': 'Segment'},
        color_discrete_map=SEGMENT_COLORS
    )
    fig.update_layout(xaxis_tickangle=-45, height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    pivot = country_df.pivot_table(
        index='country_name',
        columns='segment_name',
        values='customer_count',
        aggfunc='sum',
        fill_value=0
    )
    st.dataframe(pivot, use_container_width=True)


def main():
    """Main dashboard function."""
    st.title("📊 Retail Sales Dashboard")
    st.markdown("**Online Retail Data Warehouse** - Business Intelligence Dashboard")
    
    # Sidebar filters
    st.sidebar.header("Filters")
    
    # Date range filter
    min_date, max_date = get_date_range()
    date_range = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    # Country filter
    countries = get_countries()
    selected_countries = st.sidebar.multiselect(
        "Countries",
        options=countries,
        default=countries
    )
    
    # Product filter
    products = get_products()
    selected_products = st.sidebar.multiselect(
        "Products (Top 50 shown)",
        options=products[:50],
        default=[]
    )
    
    # Load data with filters (simplified - in production, push filters to SQL)
    st.sidebar.markdown("---")
    st.sidebar.info("Filters applied to all charts below.")
    
    # Navigation tabs
    tab1, tab2, tab3 = st.tabs(["📈 Overview", "👥 Customer Insights", "🎯 RFM Segmentation"])
    
    # Filter params dict for passing to query functions
    filter_params = {
        'date_range': date_range if len(date_range) == 2 else None,
        'selected_countries': selected_countries if selected_countries else None,
        'selected_products': selected_products if selected_products else None,
    }
    
    with tab1:
        # KPI Cards
        st.subheader("Key Performance Indicators")
        kpis = get_kpi_data(**filter_params)
        render_kpi_cards(kpis)
        
        st.markdown("---")
        
        # Monthly Trend
        st.subheader("📈 Monthly Trend")
        monthly_df = get_monthly_revenue(**filter_params)
        render_monthly_trend(monthly_df)
        
        # Top Products & Country Performance side by side
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🏆 Top Products")
            top_products_df = get_top_products(10, **filter_params)
            render_top_products(top_products_df)
        
        with col2:
            st.subheader("🌍 Country Performance")
            country_df = get_country_performance(**filter_params)
            render_country_chart(country_df)
    
    with tab2:
        st.subheader("👥 Customer Insights")
        
        # Customer segments (repeat vs one-time)
        segments_df = get_customer_segments(**filter_params)
        render_customer_insights(segments_df)
        
        st.markdown("---")
        
        # Cohort Retention
        st.subheader("📅 Cohort Retention")
        cohort_df = get_cohort_retention(**filter_params)
        render_cohort_heatmap(cohort_df)
    
    with tab3:
        st.header("🎯 RFM Segmentation Analysis")
        st.markdown("""
        **RFM (Recency, Frequency, Monetary)** segmentation classifies customers based on:
        - **Recency**: Days since last purchase (lower = more recent = better)
        - **Frequency**: Number of orders (higher = better)
        - **Monetary**: Total revenue (higher = better)
        
        Each dimension is scored 1-5 using quintiles. Combined RFM score (e.g., 555 = best in all three).
        """)
        
        # Load RFM data (RFM is customer-level, not typically filtered by date/country)
        dist_df = get_rfm_segment_distribution()
        rev_df = get_rfm_segment_revenue()
        top_df = get_top_rfm_customers()
        at_risk_df = get_at_risk_customers()
        new_df = get_new_customers()
        heatmap_df = get_rfm_heatmap_data()
        country_rfm_df = get_country_rfm_breakdown()
        
        # Segment Overview
        render_rfm_segment_overview(dist_df, rev_df)
        
        st.markdown("---")
        
        # Heatmap
        render_rfm_heatmap(heatmap_df)
        
        st.markdown("---")
        
        # Top Customers
        render_top_customers(top_df)
        
        st.markdown("---")
        
        # At Risk & New Customers
        col1, col2 = st.columns(2)
        
        with col1:
            render_at_risk_customers(at_risk_df)
        
        with col2:
            render_new_customers(new_df)
        
        st.markdown("---")
        
        # Country RFM Breakdown
        render_country_rfm(country_rfm_df)
    
    # Footer
    st.markdown("---")
    st.markdown(
        "Data Source: UCI Online Retail Dataset | "
        "Built with Streamlit, Plotly, PostgreSQL"
    )


if __name__ == "__main__":
    main()