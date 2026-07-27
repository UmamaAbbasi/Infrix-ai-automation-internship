import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
import os

# Import our modules
from scrapers.competitor_scraper import scrape_all_competitors
from processors.data_processor import (
    load_and_clean_data, 
    calculate_price_deltas, 
    get_latest_snapshot,
    summarize_market_status
)
from ai.ollama_insights import generate_competitive_insights, detect_market_alerts
from utils.alert_system import send_email_alerts

# ======================
# PAGE CONFIGURATION
# ======================
st.set_page_config(
    page_title="Competitor Intelligence War Room",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ======================
# CUSTOM CSS FOR DASHBOARD LOOK
# ======================
st.markdown("""
<style>
    /* Metric Card Styling */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 20px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin: 10px 0;
    }
    .metric-card-blue {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    }
    .metric-card-green {
        background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    }
    .metric-card-orange {
        background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
    }
    .metric-card-purple {
        background: linear-gradient(135deg, #a18cd1 0%, #fbc2eb 100%);
    }
    .metric-value {
        font-size: 32px;
        font-weight: bold;
        margin: 5px 0;
    }
    .metric-label {
        font-size: 14px;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .metric-delta {
        font-size: 13px;
        opacity: 0.8;
        margin-top: 5px;
    }
    
    /* Chart Container */
    .chart-container {
        background: white;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        margin: 10px 0;
    }
    
    /* Section Header */
    .section-header {
        font-size: 20px;
        font-weight: 600;
        color: #1a1a2e;
        margin: 25px 0 15px 0;
        padding-bottom: 10px;
        border-bottom: 3px solid #667eea;
    }
    
    /* Sidebar Styling */
    .css-1d391kg {
        background-color: #f8f9fa;
    }
    
    /* Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# ======================
# CACHING for performance
# ======================
@st.cache_data(ttl=3600)
def get_processed_data():
    """Load and process data with caching and error handling"""
    try:
        df = load_and_clean_data()
        if df is not None and not df.empty:
            df = calculate_price_deltas(df)
        return df
    except Exception as e:
        return pd.DataFrame()

# ======================
# save_scraped_data FUNCTION
# ======================
def save_scraped_data(results):
    """Save scraped results to CSV with proper error handling"""
    try:
        os.makedirs('data', exist_ok=True)
        
        if not results or len(results) == 0:
            return False, "No data to save"
        
        new_df = pd.DataFrame(results)
        
        if new_df.empty:
            return False, "Scraped data is empty"
        
        csv_path = 'data/scraped_data.csv'
        
        if os.path.exists(csv_path) and os.path.getsize(csv_path) > 0:
            try:
                existing_df = pd.read_csv(csv_path)
                combined = pd.concat([existing_df, new_df], ignore_index=True)
                combined = combined.drop_duplicates(subset=['competitor', 'tier', 'timestamp'])
            except (pd.errors.EmptyDataError, pd.errors.ParserError):
                combined = new_df
        else:
            combined = new_df
        
        combined.to_csv(csv_path, index=False)
        st.cache_data.clear()
        
        return True, len(results)
        
    except Exception as e:
        return False, str(e)

def display_welcome_screen():
    """Display welcome screen when no data exists"""
    st.info("👋 Welcome to Competitor Intelligence War Room!")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 🤖 Step 1: Scrape
        Click **'Refresh Data'** in the sidebar to automatically collect competitor pricing data.
        """)
    
    with col2:
        st.markdown("""
        ### 📊 Step 2: Analyze
        Watch as the dashboard visualizes pricing trends and detects changes.
        """)
    
    with col3:
        st.markdown("""
        ### 🧠 Step 3: Insights
        Enable AI Insights to get strategic recommendations from our local LLM.
        """)
    
    st.subheader("📋 Sample Data Structure (What you'll see)")
    sample_data = pd.DataFrame({
        'competitor': ['Notion', 'Slack', 'Asana', 'Notion', 'Slack'],
        'tier': ['Pro', 'Standard', 'Premium', 'Enterprise', 'Pro'],
        'price': [12.00, 8.25, 15.00, 20.00, 10.50],
        'currency': ['$', '$', '$', '$', '$'],
        'billing_cycle': ['monthly', 'monthly', 'monthly', 'monthly', 'monthly'],
        'timestamp': [datetime.now()] * 5,
        'trend': ['up', 'stable', 'down', 'up', 'stable']
    })
    st.dataframe(sample_data, width='stretch', hide_index=True)
    st.caption("💡 Click 'Refresh Data' to replace this sample with real competitor data!")

# ======================
# SIDEBAR - Controls
# ======================
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 10px 0;">
        <h2 style="color: #667eea; margin: 0;">⚙️ War Room</h2>
        <p style="color: #888; font-size: 12px;">Competitor Intelligence</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Refresh data button
    refresh_button = st.button("🔄 Refresh Data", type="primary", use_container_width=True)
    
    if refresh_button:
        with st.spinner("🔍 Scraping competitor websites..."):
            try:
                results = scrape_all_competitors()
                
                if results:
                    success, message = save_scraped_data(results)
                    if success:
                        st.success(f"✅ Scraped {message} records!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error(f"❌ Error saving data: {message}")
                        try:
                            new_df = pd.DataFrame(results)
                            new_df.to_csv('data/scraped_data.csv', index=False)
                            st.cache_data.clear()
                            st.success("✅ Created fresh data file!")
                            time.sleep(1)
                            st.rerun()
                        except Exception as e2:
                            st.error(f"❌ Failed to create fresh file: {e2}")
                else:
                    st.error("❌ No data scraped. Check competitor URLs.")
            except Exception as e:
                st.error(f"❌ Scraping failed: {e}")
    
    st.markdown("---")
    
    # Competitor filter
    st.subheader("🔍 Filter Competitors")
    df = get_processed_data()
    
    if not df.empty:
        all_competitors = df['competitor'].unique().tolist()
        selected_competitors = st.multiselect(
            "Select competitors to track",
            options=all_competitors,
            default=all_competitors,
            help="Choose which competitors to display on the dashboard"
        )
    else:
        selected_competitors = []
    
    st.markdown("---")
    
    # AI insights toggle
    st.subheader("🧠 AI Features")
    enable_ai = st.toggle("Enable AI Insights", value=True, help="Generate strategic recommendations using local LLM")
    st.caption("Uses Ollama with Phi3 model")
    
    st.markdown("---")
    
    # About section
    with st.expander("ℹ️ About"):
        st.markdown("""
        **Competitor Intelligence War Room** v2.0
        
        Monitor competitors automatically and get AI-powered insights.
        
        **Tech Stack:**
        - Python 3.13
        - Streamlit
        - Ollama (Phi3)
        - Pandas
        - Plotly
        """)

# ======================
# MAIN DASHBOARD
# ======================
st.markdown("""
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
    <div>
        <h1 style="color: #1a1a2e; margin: 0;">📊 Competitor Intelligence</h1>
        <p style="color: #888; margin: 5px 0 0 0;">Real-time competitor monitoring and analysis</p>
    </div>
    <div style="text-align: right;">
        <p style="color: #888; font-size: 12px; margin: 0;">Last updated</p>
        <p style="color: #1a1a2e; font-weight: 600; margin: 0;">{}</p>
    </div>
</div>
""".format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')), unsafe_allow_html=True)

# Show welcome screen if no data
if df.empty:
    display_welcome_screen()
    st.stop()

# Filter data based on selected competitors
if selected_competitors:
    filtered_df = df[df['competitor'].isin(selected_competitors)]
else:
    filtered_df = df

if filtered_df.empty:
    st.warning("⚠️ No data available for selected competitors.")
    st.stop()

# ======================
# KPI ROW - Professional Cards
# ======================
try:
    latest = get_latest_snapshot(filtered_df)
    summary = summarize_market_status(filtered_df)
    
    # Create 4 columns for KPIs
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "🏢 Competitors Tracked",
            summary.get('total_competitors', 0),
            delta=f"{summary.get('recent_changes', 0)} changes",
            help="Number of competitors currently being monitored"
        )
    
    with col2:
        st.metric(
            "💰 Average Price",
            f"${summary.get('avg_price', 0):.2f}",
            delta=f"${summary.get('min_price', 0):.2f} min",
            help="Average price across all plans"
        )
    
    with col3:
        st.metric(
            "📈 Price Increases",
            summary.get('recent_price_up', 0),
            delta="↑ recent",
            help="Number of price increases detected"
        )
    
    with col4:
        cheapest = summary.get('cheapest_competitor', 'N/A')
        st.metric(
            "🏆 Best Value",
            cheapest,
            delta=f"${summary.get('min_price', 0):.2f}",
            help="Competitor with the lowest price"
        )
    
except Exception as e:
    st.error(f"Error calculating KPIs: {e}")

# ======================
# CHARTS ROW 1 - Two Columns
# ======================
st.markdown('<div class="section-header">📈 Market Analysis</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("Price Positioning by Competitor")
    try:
        fig_price = px.box(
            filtered_df,
            x="competitor",
            y="price",
            color="competitor",
            points="all",
            title="",
            labels={"price": "Price ($)", "competitor": ""},
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_price.update_layout(showlegend=False, height=350, margin=dict(l=10, r=10, t=30, b=10))
        fig_price.update_traces(quartilemethod="linear")
        st.plotly_chart(fig_price, width='stretch', use_container_width=True)
    except Exception as e:
        st.warning(f"⚠️ Could not generate box plot: {e}")
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("Price Trends Over Time")
    try:
        fig_trend = px.line(
            filtered_df,
            x="timestamp",
            y="price",
            color="competitor",
            title="",
            labels={"price": "Price ($)", "timestamp": "Date", "competitor": ""},
            markers=True,
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_trend.update_layout(height=350, margin=dict(l=10, r=10, t=30, b=10))
        fig_trend.update_traces(marker=dict(size=8))
        st.plotly_chart(fig_trend, width='stretch', use_container_width=True)
    except Exception as e:
        st.warning(f"⚠️ Could not generate trend chart: {e}")
    st.markdown('</div>', unsafe_allow_html=True)

# ======================
# CHART ROW 2 - Full Width
# ======================
st.markdown('<div class="section-header">📋 Competitor Snapshot</div>', unsafe_allow_html=True)

try:
    display_df = latest.copy() if not latest.empty else pd.DataFrame()
    
    if not display_df.empty:
        # Add trend emoji
        if 'trend' in display_df.columns:
            display_df['trend_icon'] = display_df['trend'].apply(
                lambda x: '⬆️' if x == 'up' else '⬇️' if x == 'down' else '➖'
            )
        
        if 'significant_change' in display_df.columns:
            display_df['status'] = display_df['significant_change'].apply(
                lambda x: '⚠️ Changed' if x else '✅ Stable'
            )
        
        # Format price
        display_df['price_formatted'] = display_df['price'].apply(lambda x: f"${x:.2f}")
        
        # Select columns to display
        display_cols = ['competitor', 'tier', 'price_formatted', 'trend_icon', 'status']
        
        st.dataframe(
            display_df[display_cols],
            use_container_width=True,
            hide_index=True,
            column_config={
                "competitor": "Competitor",
                "tier": "Plan Tier",
                "price_formatted": st.column_config.Column("Price", width="small"),
                "trend_icon": st.column_config.Column("Trend", width="small"),
                "status": st.column_config.Column("Status", width="medium")
            }
        )
    else:
        st.info("No data available for snapshot")
except Exception as e:
    st.warning(f"⚠️ Could not display snapshot: {e}")

# ======================
# AI-POWERED INSIGHTS
# ======================
if enable_ai and not filtered_df.empty:
    st.markdown('<div class="section-header">🧠 AI Competitive Analysis</div>', unsafe_allow_html=True)
    
    with st.spinner("Generating insights with local LLM..."):
        insights = generate_competitive_insights(filtered_df)
    
    if insights.get('status') == 'success':
        # Create a nice box for AI insights
        st.markdown("""
        <div style="background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); 
                    border-radius: 12px; padding: 25px; margin: 10px 0;">
        """, unsafe_allow_html=True)
        st.markdown(insights['insights'])
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Alerts section
        alerts = detect_market_alerts(filtered_df)
        
        if alerts:
            st.warning(f"⚠️ {len(alerts)} market alerts detected")
            
            # Display alerts in columns
            cols = st.columns(2)
            for idx, alert in enumerate(alerts[:4]):
                with cols[idx % 2]:
                    severity = alert.get('severity', 'LOW')
                    severity_icon = "🔴" if severity == 'HIGH' else "🟡" if severity == 'MEDIUM' else "🟢"
                    st.info(f"{severity_icon} **{severity}**: {alert.get('message', 'No details')}")
            
            # Email button
            if st.button("📧 Send Email Alerts", type="primary"):
                recipient = st.text_input("Recipient Email:", value="umamaabbasi1320@gmail.com")
                if recipient and "@" in recipient and "." in recipient:
                    with st.spinner("Sending email..."):
                        result = send_email_alerts(alerts, recipient)
                        if result:
                            st.success(f"✅ Alerts sent to {recipient}")
                        else:
                            st.error("❌ Failed to send email. Check terminal for errors.")
                else:
                    st.warning("⚠️ Please enter a valid email address")
        else:
            st.info("✅ No alerts to send. All competitors are stable.")
    else:
        st.info(f"💡 AI insights unavailable: {insights.get('insights', 'Unknown error')}")

# ======================
# FOOTER
# ======================
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.caption("🏢 Competitor Intelligence War Room v2.0")
with col2:
    st.caption("🔧 Built with Streamlit, Ollama & Python")
with col3:
    st.caption(f"📊 {len(filtered_df)} data points loaded")