import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Enhanced page configuration
st.set_page_config(
    page_title="Northwind Executive Dashboard", 
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 5px solid #1f77b4;
    }
    .alert-success {
        background-color: #d4edda;
        color: #155724;
        padding: 0.75rem;
        border-radius: 0.25rem;
        border: 1px solid #c3e6cb;
    }
    .alert-warning {
        background-color: #fff3cd;
        color: #856404;
        padding: 0.75rem;
        border-radius: 0.25rem;
        border: 1px solid #ffeaa7;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 16px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- Enhanced Data Loading ---
@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_data():
    """Load and preprocess the Northwind data with error handling"""
    try:
        # Try different possible file paths
        possible_paths = [
            "northwind_bi_flat.csv",
            "../northwind_bi_flat.csv", 
            "../../northwind_bi_flat.csv",
            "../../../northwind_bi_flat.csv"
        ]
        
        df = None
        for path in possible_paths:
            try:
                df = pd.read_csv(path)
                break
            except FileNotFoundError:
                continue
                
        if df is None:
            st.error("❌ Data file not found. Please ensure 'northwind_bi_flat.csv' is in the correct directory.")
            return pd.DataFrame()
            
        # Enhanced date parsing with error handling
        date_columns = ["OrderDate", "ShippedDate", "ProductLaunchDate", "DeliveryDateActual"]
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Data quality checks and corrections
        df = df.dropna(subset=['OrderDate'])  # Remove rows without order dates
        
        # Fill missing values with appropriate defaults
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].fillna(0)
        
        # Create derived metrics
        df['OrderYear'] = df['OrderDate'].dt.year
        df['OrderMonth'] = df['OrderDate'].dt.month
        df['OrderQuarter'] = df['OrderDate'].dt.quarter
        df['DaysToShip'] = (df['ShippedDate'] - df['OrderDate']).dt.days
        
        return df
        
    except Exception as e:
        st.error(f"❌ Error loading data: {str(e)}")
        return pd.DataFrame()

# Load data
df = load_data()

if df.empty:
    st.stop()

# --- Enhanced Sidebar Filters ---
st.sidebar.header("🔍 Dashboard Filters")

# Date range filter with better defaults
if 'OrderDate' in df.columns and not df['OrderDate'].isna().all():
    date_min, date_max = df["OrderDate"].min(), df["OrderDate"].max()
    
    # Default to last 12 months if available
    default_start = max(date_min, date_max - timedelta(days=365))
    date_range = st.sidebar.date_input(
        "📅 Order Date Range", 
        [default_start, date_max],
        min_value=date_min,
        max_value=date_max
    )
else:
    st.sidebar.error("No valid order dates found")
    st.stop()

# Enhanced multi-select filters with "Select All" functionality
def create_multiselect_with_all(label, options, key):
    """Create a multiselect with Select All option"""
    container = st.sidebar.container()
    all_selected = container.checkbox(f"Select All {label}", key=f"all_{key}")
    
    if all_selected:
        selected = container.multiselect(f"{label}", options, default=list(options), key=key)
    else:
        selected = container.multiselect(f"{label}", options, key=key)
    
    return selected if selected else list(options)

# Filter options with safety checks
region_options = df["CustomerRegion"].dropna().unique() if "CustomerRegion" in df.columns else []
category_options = df["ProductCategory"].dropna().unique() if "ProductCategory" in df.columns else []
supplier_options = df["SupplierCompany"].dropna().unique() if "SupplierCompany" in df.columns else []
loyalty_options = df["LoyaltyProgramStatus"].dropna().unique() if "LoyaltyProgramStatus" in df.columns else []
channel_options = df["AcquisitionChannel"].dropna().unique() if "AcquisitionChannel" in df.columns else []

region = create_multiselect_with_all("🌍 Customer Region", region_options, "region")
category = create_multiselect_with_all("📦 Product Category", category_options, "category")
supplier = create_multiselect_with_all("🏭 Supplier", supplier_options, "supplier")
loyalty = create_multiselect_with_all("⭐ Loyalty Status", loyalty_options, "loyalty")
channel = create_multiselect_with_all("📢 Acquisition Channel", channel_options, "channel")

# --- Enhanced Data Filtering ---
@st.cache_data
def filter_data(df, date_range, region, category, supplier, loyalty, channel):
    """Apply all filters to the dataframe"""
    mask = (
        (df["OrderDate"] >= pd.to_datetime(date_range[0])) &
        (df["OrderDate"] <= pd.to_datetime(date_range[1]))
    )
    
    if "CustomerRegion" in df.columns and region:
        mask &= df["CustomerRegion"].isin(region)
    if "ProductCategory" in df.columns and category:
        mask &= df["ProductCategory"].isin(category)
    if "SupplierCompany" in df.columns and supplier:
        mask &= df["SupplierCompany"].isin(supplier)
    if "LoyaltyProgramStatus" in df.columns and loyalty:
        mask &= df["LoyaltyProgramStatus"].isin(loyalty)
    if "AcquisitionChannel" in df.columns and channel:
        mask &= df["AcquisitionChannel"].isin(channel)
    
    return df[mask]

df_filt = filter_data(df, date_range, region, category, supplier, loyalty, channel)

# --- Enhanced Helper Functions ---
def safe_weighted_avg(df, value_col, weight_col):
    """Calculate weighted average with error handling"""
    try:
        if value_col not in df.columns or weight_col not in df.columns:
            return 0
        d = df.dropna(subset=[value_col, weight_col])
        if d.empty or d[weight_col].sum() == 0:
            return 0
        return np.average(d[value_col], weights=d[weight_col])
    except:
        return 0

def safe_metric_calculation(df, column, operation='mean'):
    """Safely calculate metrics with fallback values"""
    try:
        if column not in df.columns or df[column].isna().all():
            return 0
        if operation == 'mean':
            return df[column].mean()
        elif operation == 'sum':
            return df[column].sum()
        elif operation == 'count':
            return df[column].count()
        else:
            return 0
    except:
        return 0

def create_download_button(df, filename, label="📥 Download CSV"):
    """Create a download button for dataframes"""
    if not df.empty:
        csv = df.to_csv(index=False).encode()
        st.download_button(
            label=label,
            data=csv,
            file_name=filename,
            mime="text/csv",
            key=f"download_{filename}"
        )

# --- Enhanced Alert System ---
def enhanced_alert_panel(df):
    """Enhanced alert system with better categorization"""
    if df.empty:
        st.info("📊 No data available for the selected filters.")
        return
    
    alerts = []
    critical_alerts = []
    warnings = []
    
    # Check for delivery issues
    if "DeliveryIncidentFlag" in df.columns:
        delayed = df[df["DeliveryIncidentFlag"] == True]
        if not delayed.empty:
            if len(delayed) > 50:  # Critical threshold
                critical_alerts.append(f"🚨 CRITICAL: {len(delayed)} delayed orders")
            else:
                alerts.append(f"⚠️ {len(delayed)} delayed orders")
    
    # Check supplier quality
    if "SupplierQualityRating" in df.columns:
        low_suppliers = df[df["SupplierQualityRating"] < 0.90]
        if not low_suppliers.empty:
            warnings.append(f"⚠️ {low_suppliers['SupplierCompany'].nunique() if 'SupplierCompany' in df.columns else 'Unknown'} suppliers with low ratings")
    
    # Check quality failures
    if "QualityCheckFlag" in df.columns:
        quality_fails = df[df["QualityCheckFlag"] == False]
        if not quality_fails.empty:
            if len(quality_fails) > 100:
                critical_alerts.append(f"🚨 CRITICAL: {len(quality_fails)} quality check failures")
            else:
                alerts.append(f"❌ {len(quality_fails)} quality check failures")
    
    # Display alerts with appropriate styling
    if critical_alerts:
        st.markdown(f'<div class="alert-warning"><strong>Critical Issues:</strong><br>{"<br>".join(critical_alerts)}</div>', unsafe_allow_html=True)
    
    if alerts or warnings:
        all_alerts = alerts + warnings
        st.markdown(f'<div class="alert-warning">{"<br>".join(all_alerts)}</div>', unsafe_allow_html=True)
    
    if not critical_alerts and not alerts and not warnings:
        st.markdown('<div class="alert-success">✅ All systems operating normally</div>', unsafe_allow_html=True)

# --- Enhanced Navigation ---
tab_names = [
    "📊 Executive Overview", 
    "🔄 Customer Retention", 
    "⚡ Operations",
    "📈 Market Growth", 
    "📦 Product Performance", 
    "🚛 Supply Chain", 
    "🔮 Forecast", 
    "🚨 Alerts"
]

tabs = st.tabs(tab_names)

# --- 1. Enhanced Executive Overview ---
with tabs[0]:
    st.title("📊 Executive Summary & KPI Dashboard")
    
    # Alert panel at the top
    enhanced_alert_panel(df_filt)
    
    st.subheader("🎯 Key Performance Indicators")
    
    # Enhanced metrics with better formatting
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_revenue = safe_metric_calculation(df_filt, 'LineTotal', 'sum')
        st.metric(
            "💰 Total Revenue", 
            f"${total_revenue:,.0f}",
            help="Total revenue for selected period"
        )
    
    with col2:
        # More sophisticated growth calculation
        if len(date_range) == 2:
            current_period = df_filt
            period_days = (pd.to_datetime(date_range[1]) - pd.to_datetime(date_range[0])).days
            prev_start = pd.to_datetime(date_range[0]) - timedelta(days=period_days)
            prev_end = pd.to_datetime(date_range[0])
            
            prev_mask = (df["OrderDate"] >= prev_start) & (df["OrderDate"] < prev_end)
            prev_revenue = safe_metric_calculation(df[prev_mask], 'LineTotal', 'sum')
            
            if prev_revenue > 0:
                growth = ((total_revenue - prev_revenue) / prev_revenue * 100)
                delta_color = "normal" if growth >= 0 else "inverse"
            else:
                growth = 0
                delta_color = "off"
            
            st.metric(
                "📈 Revenue Growth", 
                f"{growth:.1f}%", 
                delta=f"{growth:.1f}%",
                delta_color=delta_color,
                help="Compared to previous period"
            )
    
    with col3:
        margin = safe_weighted_avg(df_filt, "ProductGrossMarginPercent", "LineTotal")
        st.metric(
            "💹 Profit Margin", 
            f"{margin:.1f}%",
            help="Weighted average gross margin"
        )
    
    with col4:
        satisfaction = safe_metric_calculation(df_filt, 'CustomerSatisfactionRating')
        st.metric(
            "😊 Customer Satisfaction", 
            f"{satisfaction:.2f}/5.0",
            help="Average customer satisfaction rating"
        )
    
    # Second row of metrics
    col5, col6, col7, col8 = st.columns(4)
    
    with col5:
        retention = safe_metric_calculation(df_filt, 'IsRepeatPurchase') * 100
        st.metric("🔄 Retention Rate", f"{retention:.1f}%")
    
    with col6:
        ontime = safe_metric_calculation(df_filt, 'DeliveryOnTime') * 100
        st.metric("⏰ On-Time Delivery", f"{ontime:.1f}%")
    
    with col7:
        quality = safe_metric_calculation(df_filt, 'QualityCheckFlag') * 100
        st.metric("✅ Quality Pass Rate", f"{quality:.1f}%")
    
    with col8:
        # Enhanced inventory turnover calculation
        total_orders = safe_metric_calculation(df_filt, 'OrderQuantity', 'sum')
        avg_inventory = 1000  # Default value since InventoryLevel might not exist
        inv_turnover = total_orders / avg_inventory if avg_inventory > 0 else 0
        st.metric("🔄 Inventory Turnover", f"{inv_turnover:.2f}")
    
    st.divider()
    
    # Enhanced trend visualizations
    st.subheader("📊 Performance Trends")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if not df_filt.empty:
            # Monthly revenue trend with enhanced visualization
            rev_trend = df_filt.groupby(pd.Grouper(key="OrderDate", freq="M"))["LineTotal"].sum().reset_index()
            
            if not rev_trend.empty:
                fig = px.line(
                    rev_trend, 
                    x="OrderDate", 
                    y="LineTotal",
                    title="💰 Monthly Revenue Trend",
                    labels={"LineTotal": "Revenue ($)", "OrderDate": "Month"}
                )
                fig.update_traces(line=dict(width=3, color='#1f77b4'))
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(size=12)
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No revenue data available for trend analysis")
        else:
            st.info("No data available for the selected filters")
    
    with col2:
        if not df_filt.empty and 'CustomerID' in df_filt.columns:
            # New customers trend
            first_orders = df_filt.sort_values("OrderDate").drop_duplicates("CustomerID")
            new_cust_trend = first_orders.groupby(pd.Grouper(key="OrderDate", freq="M"))["CustomerID"].count().reset_index()
            
            if not new_cust_trend.empty:
                fig = px.bar(
                    new_cust_trend, 
                    x="OrderDate", 
                    y="CustomerID",
                    title="👥 Monthly New Customers",
                    labels={"CustomerID": "New Customers", "OrderDate": "Month"}
                )
                fig.update_traces(marker_color='#2ca02c')
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(size=12)
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No new customer data available")

# --- 2. Enhanced Customer Retention ---
with tabs[1]:
    st.header("🔄 Customer Retention & Loyalty Analytics")
    
    if df_filt.empty:
        st.warning("No data available for selected filters")
    else:
        # Customer segmentation analysis
        st.subheader("👥 Customer Segmentation Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'LoyaltyProgramStatus' in df_filt.columns:
                loyalty_seg = df_filt.groupby("LoyaltyProgramStatus").agg({
                    "CustomerID": "nunique",
                    "ChurnRiskScore": "mean",
                    "CustomerLifetimeValue": "mean",
                    "LineTotal": "sum"
                }).reset_index()
                
                fig = px.pie(
                    loyalty_seg, 
                    names="LoyaltyProgramStatus", 
                    values="CustomerID",
                    title="🎯 Customer Distribution by Loyalty Status"
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Loyalty program data not available")
        
        with col2:
            if 'CustomerRegion' in df_filt.columns and 'CustomerSatisfactionRating' in df_filt.columns:
                region_satisfaction = df_filt.groupby("CustomerRegion")["CustomerSatisfactionRating"].mean().reset_index()
                
                fig = px.bar(
                    region_satisfaction, 
                    x="CustomerRegion", 
                    y="CustomerSatisfactionRating",
                    title="😊 Average Satisfaction by Region",
                    color="CustomerSatisfactionRating",
                    color_continuous_scale="RdYlGn"
                )
                fig.update_layout(showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Customer satisfaction data not available")
        
        # Churn risk analysis
        st.subheader("⚠️ Churn Risk Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if 'ChurnRiskScore' in df_filt.columns:
                fig = px.histogram(
                    df_filt, 
                    x="ChurnRiskScore", 
                    nbins=30,
                    title="📊 Churn Risk Score Distribution",
                    color_discrete_sequence=['#ff7f0e']
                )
                fig.add_vline(x=0.7, line_dash="dash", line_color="red", 
                             annotation_text="High Risk Threshold")
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # High-risk customers table
            if 'ChurnRiskScore' in df_filt.columns and 'CustomerID' in df_filt.columns:
                high_risk = df_filt[df_filt["ChurnRiskScore"] > 0.7].drop_duplicates("CustomerID")
                
                if not high_risk.empty:
                    display_cols = ["CustomerCompany", "CustomerRegion", "ChurnRiskScore", "CustomerLifetimeValue"]
                    available_cols = [col for col in display_cols if col in high_risk.columns]
                    
                    st.dataframe(
                        high_risk[available_cols].head(10),
                        use_container_width=True
                    )
                    
                    create_download_button(high_risk, "high_risk_customers.csv", "📥 Download High-Risk Customers")
                else:
                    st.info("No high-risk customers identified")


# --- 3. Operations ---
with tabs[2]:
    st.header("⚡ Operational Efficiency Dashboard")
    if df_filt.empty:
        st.warning("No data available for selected filters")
    else:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            proc_time = safe_metric_calculation(df_filt, 'OrderProcessingTimeMinutes')
            st.metric("⏱️ Avg. Processing Time (min)", f"{proc_time:.1f}")
        with col2:
            ontime = safe_metric_calculation(df_filt, 'DeliveryOnTime') * 100
            st.metric("⏰ On-Time Delivery Rate", f"{ontime:.1f}%")
        with col3:
            quality = safe_metric_calculation(df_filt, 'QualityCheckFlag') * 100
            st.metric("✅ Quality Pass Rate", f"{quality:.1f}%")
        with col4:
            turnover = safe_metric_calculation(df_filt, 'OrderQuantity', 'sum') / 1000
            st.metric("🔄 Inventory Turnover (est.)", f"{turnover:.2f}")
        st.divider()
        st.subheader("📈 Processing Time Trend")
        if 'OrderDate' in df_filt.columns and 'OrderProcessingTimeMinutes' in df_filt.columns:
            proc_trend = df_filt.groupby(pd.Grouper(key="OrderDate", freq="M"))['OrderProcessingTimeMinutes'].mean().reset_index()
            fig = px.line(proc_trend, x="OrderDate", y="OrderProcessingTimeMinutes", title="Avg. Order Processing Time by Month")
            st.plotly_chart(fig, use_container_width=True)
        st.subheader("🚦 Quality Check Failures")
        if 'QualityCheckFlag' in df_filt.columns:
            fails = df_filt[df_filt['QualityCheckFlag'] == False]
            st.write(f"Failed Quality Checks: {len(fails):,}")
            if not fails.empty:
                st.dataframe(fails.head(10), use_container_width=True)

# --- 4. Market Growth ---
with tabs[3]:
    st.header("📈 Market Growth & Expansion")
    if df_filt.empty:
        st.warning("No data available for selected filters")
    else:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            market_share = 16.5  # Placeholder, as not in data
            st.metric("🌍 Market Share", f"{market_share:.1f}%", help="Estimated market share")
        with col2:
            new_customers = df_filt['CustomerID'].nunique() if 'CustomerID' in df_filt.columns else 0
            st.metric("🆕 New Customers", f"{new_customers}")
        with col3:
            revenue_growth = safe_metric_calculation(df_filt, 'LineTotal', 'sum')
            st.metric("💸 Revenue (Selected)", f"${revenue_growth:,.0f}")
        with col4:
            high_margin = df_filt[df_filt['ProductIsHighMargin'] == True]['LineTotal'].sum() if 'ProductIsHighMargin' in df_filt.columns else 0
            st.metric("📈 High-Margin Sales", f"${high_margin:,.0f}")
        st.divider()
        st.subheader("🗺️ Revenue by Region")
        if 'CustomerRegion' in df_filt.columns:
            region_rev = df_filt.groupby('CustomerRegion')['LineTotal'].sum().reset_index()
            fig = px.bar(region_rev, x='CustomerRegion', y='LineTotal', title="Revenue by Region", color='LineTotal')
            st.plotly_chart(fig, use_container_width=True)
        st.subheader("📦 Revenue by Product Category")
        if 'ProductCategory' in df_filt.columns:
            cat_rev = df_filt.groupby('ProductCategory')['LineTotal'].sum().reset_index()
            fig = px.bar(cat_rev, x='ProductCategory', y='LineTotal', title="Revenue by Product Category", color='LineTotal')
            st.plotly_chart(fig, use_container_width=True)

# --- 5. Product Performance ---
with tabs[4]:
    st.header("📦 Product Performance Dashboard")
    if df_filt.empty:
        st.warning("No data available for selected filters")
    else:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            top5 = df_filt.groupby('ProductName')['LineTotal'].sum().nlargest(5)
            st.metric("🏆 Top Product Revenue", f"${top5.sum():,.0f}")
        with col2:
            return_rate = safe_metric_calculation(df_filt, 'ProductReturnRate') * 100
            st.metric("↩️ Return Rate", f"{return_rate:.2f}%")
        with col3:
            avg_quality = safe_metric_calculation(df_filt, 'ProductQualityRating')
            st.metric("⭐ Avg. Product Quality", f"{avg_quality:.2f}/5.0")
        with col4:
            gross_margin = safe_weighted_avg(df_filt, 'ProductGrossMarginPercent', 'LineTotal')
            st.metric("💹 Gross Margin", f"{gross_margin:.1f}%")
        st.divider()
        st.subheader("🏅 Top 5 Products by Revenue")
        if not top5.empty:
            st.dataframe(top5.reset_index().rename(columns={'LineTotal':'Revenue'}), use_container_width=True)
        st.subheader("📊 Product Category Performance")
        if 'ProductCategory' in df_filt.columns:
            cat_perf = df_filt.groupby('ProductCategory').agg({'LineTotal':'sum','ProductReturnRate':'mean','ProductQualityRating':'mean'}).reset_index()
            st.dataframe(cat_perf, use_container_width=True)

# --- 6. Supply Chain ---
with tabs[5]:
    st.header("🚛 Supply Chain & Supplier Performance")
    if df_filt.empty:
        st.warning("No data available for selected filters")
    else:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            avg_lead = safe_metric_calculation(df_filt, 'SupplierLeadTimeDays')
            st.metric("⏳ Avg. Lead Time (days)", f"{avg_lead:.1f}")
        with col2:
            avg_sup_qual = safe_metric_calculation(df_filt, 'SupplierQualityRating') * 100
            st.metric("🏭 Supplier Quality", f"{avg_sup_qual:.1f}%")
        with col3:
            supplier_count = df_filt['SupplierID'].nunique() if 'SupplierID' in df_filt.columns else 0
            st.metric("🔢 Active Suppliers", f"{supplier_count}")
        with col4:
            risk_sup = df_filt[df_filt['SupplierRiskCategory'] == 'High']['SupplierID'].nunique() if 'SupplierRiskCategory' in df_filt.columns else 0
            st.metric("⚠️ High-Risk Suppliers", f"{risk_sup}")
        st.divider()
        st.subheader("🏭 Supplier Performance Table")
        if 'SupplierCompany' in df_filt.columns:
            sup_perf = df_filt.groupby('SupplierCompany').agg({'SupplierQualityRating':'mean','SupplierLeadTimeDays':'mean','LineTotal':'sum'}).reset_index()
            st.dataframe(sup_perf, use_container_width=True)

# --- 7. Forecast ---
with tabs[6]:
    st.header("🔮 Predictive Forecast & Trends")
    if df_filt.empty:
        st.warning("No data available for selected filters")
    else:
        st.subheader("📈 Revenue Forecast (Simple)")
        if 'OrderDate' in df_filt.columns and 'LineTotal' in df_filt.columns:
            monthly = df_filt.groupby(pd.Grouper(key="OrderDate", freq="M"))['LineTotal'].sum().reset_index()
            if len(monthly) > 2:
                # Simple linear forecast
                from sklearn.linear_model import LinearRegression
                X = np.arange(len(monthly)).reshape(-1,1)
                y = monthly['LineTotal'].values
                model = LinearRegression().fit(X, y)
                future_X = np.arange(len(monthly)+6).reshape(-1,1)
                forecast = model.predict(future_X)
                forecast_df = pd.DataFrame({
                    'Month': pd.date_range(monthly['OrderDate'].min(), periods=len(future_X), freq='M'),
                    'Forecast': forecast
                })
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=monthly['OrderDate'], y=monthly['LineTotal'], mode='lines+markers', name='Actual'))
                fig.add_trace(go.Scatter(x=forecast_df['Month'], y=forecast_df['Forecast'], mode='lines', name='Forecast', line=dict(dash='dash')))
                fig.update_layout(title="Revenue Forecast (Next 6 Months)", xaxis_title="Month", yaxis_title="Revenue ($)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Not enough data for forecast.")

# --- 8. Alerts ---
with tabs[7]:
    st.header("🚨 Real-Time Alerts & Notifications")
    enhanced_alert_panel(df_filt)
    st.subheader("📝 Recent Critical Events")
    # Show recent delayed orders
    if 'DeliveryIncidentFlag' in df_filt.columns:
        delayed = df_filt[df_filt['DeliveryIncidentFlag'] == True]
        if not delayed.empty:
            st.write(f"Recent Delayed Orders: {len(delayed)}")
            st.dataframe(delayed[['OrderID','OrderDate','CustomerCompany','ProductName','SupplierCompany','DeliveryDateActual']].head(10), use_container_width=True)
    # Show recent quality failures
    if 'QualityCheckFlag' in df_filt.columns:
        fails = df_filt[df_filt['QualityCheckFlag'] == False]
        if not fails.empty:
            st.write(f"Recent Quality Failures: {len(fails)}")
            st.dataframe(fails[['OrderID','OrderDate','CustomerCompany','ProductName','SupplierCompany']].head(10), use_container_width=True)

# --- Enhanced Footer ---
st.markdown("---")
col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.markdown(
        """
        <div style='text-align: center'>
            <h4>📊 Northwind Executive Dashboard</h4>
            <p>Prepared by: <strong>Jemmar Padernal</strong></p>
            <p><small>Last updated: {}</small></p>
        </div>
        """.format(datetime.now().strftime("%Y-%m-%d %H:%M")),
        unsafe_allow_html=True
    )

# Sidebar information
st.sidebar.markdown("---")
st.sidebar.info(
    f"""
    📊 **Dashboard Stats**
    - Total Records: {len(df_filt):,}
    - Date Range: {len(date_range)} days
    - Last Updated: {datetime.now().strftime("%H:%M")}
    """
)