import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from sqlalchemy import create_engine
import os

# 1. Page Config
st.set_page_config(
    page_title="BNR Momo File Data",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Comprehensive Modern CSS Styling
st.markdown("""
    <style>
    .stApp { background-color: #F5EBE6; }
    [data-testid="stSidebar"] { background-color: #3D1E07 !important; border-right: 1px solid #5C2E0B; }
    [data-testid="stSidebar"] * { color: #F5EBE6 !important; }
    
    /* Fixed Sidebar Navigation Radio Buttons */
    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        background-color: #FCEFD2 !important; 
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 6px;
        border: 1px solid #D4AF37;
        display: block;
        cursor: pointer;
    }
    /* Force the text inside the radio buttons to be dark brown */
    [data-testid="stSidebar"] div[role="radiogroup"] > label p, 
    [data-testid="stSidebar"] div[role="radiogroup"] > label div {
        color: #5C2E0B !important; 
        font-weight: 600 !important;
    }
    
    .block-container { padding-top: 4rem; padding-bottom: 2rem; }
    
    /* Hide the predefined range selector in the Streamlit DatePicker popover */
    div[data-baseweb="popover"] [data-baseweb="select"] {
        display: none !important;
    }
    
    /* Custom Toggle Styling */
    div.stRadio > div[role="radiogroup"] > label {
        background-color: #FCEFD2;
        padding: 8px 16px;
        border-radius: 6px;
        border: 1px solid #D4AF37;
        color: #5C2E0B !important;
        font-weight: 600;
        margin-right: 10px;
    }
    
    /* KPI Card Alternating Theme Classes */
    .kpi-card-brown { background: #5C2E0B; color: white; padding: 18px; border-radius: 12px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    .kpi-card-gold { background: #FCEFD2; border: 1px solid #D4AF37; padding: 18px; border-radius: 12px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
    .kpi-card-red { background: #8B2222; color: white; padding: 18px; border-radius: 12px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    
    .kpi-title-light { color: #E2D9CE; font-size: 11px; text-transform: uppercase; font-weight: 700; margin-bottom: 4px; }
    .kpi-title-dark { color: #5C2E0B; font-size: 11px; text-transform: uppercase; font-weight: 700; margin-bottom: 4px; }
    .kpi-title-red { color: #F5C6C6; font-size: 11px; text-transform: uppercase; font-weight: 700; margin-bottom: 4px; }
    
    .kpi-value-main-light { font-size: 26px; font-weight: 800; line-height: 1.2; color: #D4AF37; }
    .kpi-value-main-dark { font-size: 26px; font-weight: 800; line-height: 1.2; color: #5C2E0B; }
    .kpi-value-main-red { font-size: 26px; font-weight: 800; line-height: 1.2; color: #FF9999; }
    
    .kpi-subtitle-light { font-size: 10px; opacity: 0.85; margin-top: 4px; color: #FFFFFF; }
    .kpi-subtitle-dark { font-size: 10px; opacity: 0.85; margin-top: 4px; color: #5C2E0B; }
    .kpi-subtitle-red { font-size: 10px; opacity: 0.85; margin-top: 4px; color: #FFFFFF; }
    </style>
""", unsafe_allow_html=True)

# Helper function for ordinal dates (e.g., 10th, 1st, 2nd)
def get_ordinal(n):
    if 11 <= (n % 100) <= 13: return str(n) + 'th'
    return str(n) + {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')

# 3. Sidebar Navigation 
with st.sidebar:
    if os.path.exists("/home/hmichelle/projects/nbr.jpg"):
        st.image("/home/hmichelle/projects/nbr.jpg", width=120)
        st.write("") # Quick spacer
    
    st.markdown("<div style='color: #E2D9CE; font-weight: 600; font-size: 15px; margin-bottom: 10px;'>Navigation</div>", unsafe_allow_html=True)
    view = st.radio("Navigation", ["Ingestion Dashboard", "Alert Tracking"], index=0, label_visibility="collapsed")
    st.divider()
    st.caption("National Bank of Rwanda © 2026")

# Main Title at the top of the page
st.markdown("<h1 style='color: #3D1E07; margin-top: 0px; margin-bottom: 20px;'>BNR Momo File Data</h1>", unsafe_allow_html=True)

# Database Connection & Safe Data Loader
db_uri = 'postgresql://hmichelle:"YOUR_PASSWORD_HERE"@127.0.0.1:5432/momo_dump'

@st.cache_resource
def init_connection():
    return create_engine(db_uri)

@st.cache_data(ttl=600, show_spinner="Fetching latest logs...")
def load_data():
    engine = init_connection()
    df = pd.DataFrame(columns=["Timestamp", "Rows", "Is_Empty"])
    try:
        query = "SELECT file_name, file_date, file_time, number_of_rows FROM track_dump.file_info"
        df_db = pd.read_sql(query, con=engine)
        if not df_db.empty:
            df['Timestamp'] = pd.to_datetime(df_db['file_date'].astype(str) + ' ' + df_db['file_time'].astype(str), errors='coerce')
            df['Rows'] = pd.to_numeric(df_db['number_of_rows'], errors='coerce').fillna(0)
            df['Is_Empty'] = df['Rows'] == 0
            df = df.dropna(subset=['Timestamp']).sort_values('Timestamp').reset_index(drop=True)
    except Exception as e:
        print(f"DB Error: {e}") 
        pass
    return df

df_files = load_data()

# Improved Chart Theme Function
def apply_chart_theme(fig, x_title, y_title):
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=60, b=20),
        font=dict(color="#3D1E07", family="Arial, Helvetica, sans-serif", size=13),
        xaxis=dict(
            title=dict(text=x_title, font=dict(size=14, weight="bold")), 
            showgrid=False, 
            linecolor="#5C2E0B", 
            ticks="outside"
        ),
        yaxis=dict(
            title=dict(text=y_title, font=dict(size=14, weight="bold")), 
            gridcolor="rgba(92, 46, 11, 0.1)", 
            zeroline=False
        )
    )
    return fig

# VIEW 1: INGESTION DASHBOARD
if view == "Ingestion Dashboard":
    
    c1, c2 = st.columns([1, 1])
    with c1:
        time_mode = st.selectbox(
            "Timeframe View", 
            ["Latest Week", "Latest Date", "Time Range"],
            index=0
        )
        
    start_date, end_date = None, None
    max_timestamp = df_files['Timestamp'].max() if not df_files.empty else pd.Timestamp(datetime.today())
    
    if time_mode == "Latest Date":
        start_date = end_date = max_timestamp.date()
        
    elif time_mode == "Latest Week":
        days_since_monday = max_timestamp.weekday()
        start_date = (max_timestamp - timedelta(days=days_since_monday)).date()
        end_date = max_timestamp.date()
        
    elif time_mode == "Time Range":
        with c2:
            default_start = (max_timestamp - timedelta(days=7)).date()
            selected_range = st.date_input("Select Date Range", value=(default_start, max_timestamp.date()))
            if isinstance(selected_range, tuple):
                if len(selected_range) == 2:
                    start_date, end_date = selected_range
                elif len(selected_range) == 1:
                    start_date = end_date = selected_range[0]
            else:
                start_date = end_date = selected_range

    st.write("")

    # Filter Data
    if start_date and end_date and not df_files.empty:
        mask = (df_files['Timestamp'].dt.date >= start_date) & (df_files['Timestamp'].dt.date <= end_date)
        df_filtered = df_files.loc[mask]
    else:
        df_filtered = pd.DataFrame(columns=df_files.columns)

    # Metrics Calculations
    total_lifetime_files = len(df_files)
    total_lifetime_rows = int(df_files['Rows'].sum()) if not df_files.empty else 0
    total_period_files = len(df_filtered)
    total_period_rows = int(df_filtered['Rows'].sum()) if not df_filtered.empty else 0
    total_empty_files = int(df_filtered['Is_Empty'].sum()) if not df_filtered.empty else 0

    behavior_text = "N/A"
    if not df_filtered.empty:
        time_span = df_filtered['Timestamp'].max() - df_filtered['Timestamp'].min()
        hours_span = max(time_span.total_seconds() / 3600, 1)
        rate = len(df_filtered) / hours_span
        behavior_text = f"~{rate:.1f} files / hr"

    # KPI Layout (Now 5 columns)
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        st.markdown(f"""
            <div class="kpi-card-brown">
                <div class="kpi-title-light">Lifetime Files</div>
                <div class="kpi-value-main-light">{total_lifetime_files:,}</div>
                <div class="kpi-subtitle-light">All-Time Files</div>
            </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
            <div class="kpi-card-gold">
                <div class="kpi-title-dark">Lifetime Rows</div>
                <div class="kpi-value-main-dark">{total_lifetime_rows:,}</div>
                <div class="kpi-subtitle-dark">All-Time Rows Ingested</div>
            </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
            <div class="kpi-card-brown">
                <div class="kpi-title-light">Period Files & Rows</div>
                <div class="kpi-value-main-light">{total_period_files:,}</div>
                <div class="kpi-subtitle-light"><b>{total_period_rows:,} Rows in View</b></div>
            </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
            <div class="kpi-card-gold">
                <div class="kpi-title-dark">Behavioral Pace</div>
                <div class="kpi-value-main-dark">{behavior_text}</div>
                <div class="kpi-subtitle-dark">Average Ingestion Rate</div>
            </div>
        """, unsafe_allow_html=True)
    with k5:
        st.markdown(f"""
            <div class="kpi-card-red">
                <div class="kpi-title-red">Empty Files</div>
                <div class="kpi-value-main-red">{total_empty_files:,}</div>
                <div class="kpi-subtitle-red">Zero-row files received</div>
            </div>
        """, unsafe_allow_html=True)

    st.write("---")
    
    # Chart Controls
    col_title, col_toggle = st.columns([1, 1])
    with col_title:
        st.markdown("<h3 style='margin-top: 0px;'>Ingestion Behavior Trend</h3>", unsafe_allow_html=True)
    with col_toggle:
        chart_metric = st.radio("Toggle Metric:", ["Files Received", "Rows Ingested"], horizontal=True, label_visibility="collapsed")

    # Helper function for dynamic aggregation
    def get_aggregated_data(df, time_col, metric):
        if df.empty:
            return pd.DataFrame(columns=['Time_Unit', 'Value'])
        
        df_copy = df.copy()
        df_copy['Time_Unit'] = df_copy['Timestamp'].dt.hour if time_col == 'hour' else df_copy['Timestamp'].dt.date
        
        if metric == "Files Received":
            return df_copy.groupby('Time_Unit').size().reset_index(name='Value')
        else:
            return df_copy.groupby('Time_Unit')['Rows'].sum().reset_index(name='Value')

    # Visual Trend Chart
    if start_date and end_date:
        is_single_day = (time_mode == "Latest Date") or (time_mode == "Time Range" and start_date == end_date)

        if is_single_day:
            chart_data = get_aggregated_data(df_filtered, 'hour', chart_metric)
            
            full_hours = pd.DataFrame({'Time_Unit': range(24)})
            chart_data = pd.merge(full_hours, chart_data, on='Time_Unit', how='left').fillna({'Value': 0})
            
            fig = px.line(chart_data, x='Time_Unit', y='Value', title=f"Hourly Breakdown ({start_date})", color_discrete_sequence=["#5C2E0B"], markers=True)
            fig.update_xaxes(dtick=2, tickmode="linear", range=[-0.5, 23.5])
            fig.update_traces(hovertemplate="<b>Hour:</b> %{x}:00<br><b>" + chart_metric + ":</b> %{y:,}<extra></extra>", line=dict(width=3), marker=dict(size=8))
            fig = apply_chart_theme(fig, "Hour of Day", chart_metric)
            st.plotly_chart(fig, use_container_width=True)

        elif time_mode == "Latest Week":
            chart_data = get_aggregated_data(df_filtered, 'date', chart_metric)
            
            full_date_range = pd.date_range(start=start_date, end=end_date).date
            df_full_dates = pd.DataFrame({'Time_Unit': full_date_range})
            chart_data = pd.merge(df_full_dates, chart_data, on='Time_Unit', how='left').fillna({'Value': 0})
            
            chart_data['Day_Name'] = pd.to_datetime(chart_data['Time_Unit']).dt.day_name()
            
            title_end_date = start_date + timedelta(days=7)
            chart_title = f"{get_ordinal(start_date.day)} to {get_ordinal(title_end_date.day)} {start_date.strftime('%B %Y')}"
            
            fig = px.bar(chart_data, x='Day_Name', y='Value', title=chart_title, color_discrete_sequence=["#5C2E0B"])
            fig.update_traces(hovertemplate="<b>%{x}:</b> %{y:,} <extra></extra>")
            fig.update_xaxes(type='category') 
            
            fig = apply_chart_theme(fig, "Day of the Week", chart_metric)
            st.plotly_chart(fig, use_container_width=True)

        elif time_mode == "Time Range":
            chart_data = get_aggregated_data(df_filtered, 'date', chart_metric)

            full_date_range = pd.date_range(start=start_date, end=end_date).date
            df_full_dates = pd.DataFrame({'Time_Unit': full_date_range})
            chart_data = pd.merge(df_full_dates, chart_data, on='Time_Unit', how='left').fillna({'Value': 0})
            
            fig = px.bar(chart_data, x='Time_Unit', y='Value', title="Timeline Behavior Trend", color_discrete_sequence=["#5C2E0B"])
            fig.update_traces(hovertemplate="<b>Date:</b> %{x}<br><b>" + chart_metric + ":</b> %{y:,}<extra></extra>")
            fig.update_xaxes(type='category')
            
            fig = apply_chart_theme(fig, "Date", chart_metric)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Please select a complete date range to view the chart.")

# VIEW 2: ALERT TRACKING
elif view == "Alert Tracking":
    st.markdown("<h3 style='margin-top: 0px;'>Alert Notification Analytics</h3>", unsafe_allow_html=True)
    
    log_file = "/home/hmichelle/projects/alert_logs.csv"
    
    # Check if the log file exists using the hardcoded absolute path
    if os.path.exists(log_file):
        # Load the logs
        df_alerts = pd.read_csv(log_file)
        
        # Calculate Metrics
        total_alerts = len(df_alerts)
        last_alert_time = df_alerts['Timestamp'].max() if not df_alerts.empty else "N/A"
        
        # Display 2 KPI cards using your existing CSS classes
        a1, a2 = st.columns(2)
        with a1:
            st.markdown(f"""
                <div class="kpi-card-brown">
                    <div class="kpi-title-light">Total Alerts Triggered</div>
                    <div class="kpi-value-main-light">{total_alerts:,}</div>
                    <div class="kpi-subtitle-light">Lifetime automated emails sent</div>
                </div>
            """, unsafe_allow_html=True)
        with a2:
            st.markdown(f"""
                <div class="kpi-card-gold">
                    <div class="kpi-title-dark">Last Alert Timestamp</div>
                    <div class="kpi-value-main-dark" style="font-size: 22px;">{last_alert_time}</div>
                    <div class="kpi-subtitle-dark">Most recent pipeline stall</div>
                </div>
            """, unsafe_allow_html=True)
            
        st.write("---")
        st.markdown("<h4 style='color: #3D1E07;'>Recent Alert History</h4>", unsafe_allow_html=True)
        
        # Clean up the dataframe for display (sort newest first)
        df_alerts['Timestamp'] = pd.to_datetime(df_alerts['Timestamp'])
        df_alerts = df_alerts.sort_values(by="Timestamp", ascending=False).reset_index(drop=True)
        
        # Keep only the first 3 columns
        df_table = df_alerts[['Timestamp', 'Target Email', 'Subject']]
        
        # Display as a beautiful interactive table
        st.dataframe(
            df_table, 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "Timestamp": st.column_config.DatetimeColumn("Date & Time", format="MMM DD, YYYY - hh:mm A"),
                "Target Email": "Recipient",
                "Subject": "Alert Subject"
            }
        )
        
        st.write("---")
        
        # --- NEW ALERT LINE CHART CONTROLS ---
        c_alert_title, c_alert_toggle = st.columns([1, 1])
        with c_alert_title:
            st.markdown("<h4 style='color: #3D1E07; margin-top: 0px;'>Alerts Over Time</h4>", unsafe_allow_html=True)
        with c_alert_toggle:
            alert_chart_mode = st.radio("Chart View:", ["All Time", "Time Range"], horizontal=True, label_visibility="collapsed")
            
        df_alerts_chart = df_alerts.copy()
        
        # Determine the start and end dates based on the toggle
        if alert_chart_mode == "Time Range":
            default_start = (df_alerts_chart['Timestamp'].max() - timedelta(days=7)).date() if not df_alerts_chart.empty else datetime.today().date()
            default_end = df_alerts_chart['Timestamp'].max().date() if not df_alerts_chart.empty else datetime.today().date()
            
            # Use key="alert_range" so it doesn't conflict with the other page's date picker
            selected_alert_range = st.date_input("Select Alert Range", value=(default_start, default_end), key="alert_range")
            
            if isinstance(selected_alert_range, tuple):
                if len(selected_alert_range) == 2:
                    a_start, a_end = selected_alert_range
                elif len(selected_alert_range) == 1:
                    a_start = a_end = selected_alert_range[0]
                else:
                    a_start = a_end = default_end
            else:
                a_start = a_end = selected_alert_range
        else:
            # "All Time" mode: grabs the absolute earliest and latest dates in the alert history
            a_start = df_alerts_chart['Timestamp'].min().date() if not df_alerts_chart.empty else datetime.today().date()
            a_end = df_alerts_chart['Timestamp'].max().date() if not df_alerts_chart.empty else datetime.today().date()
            
        # Filter the alert dataframe by the resolved dates
        mask = (df_alerts_chart['Timestamp'].dt.date >= a_start) & (df_alerts_chart['Timestamp'].dt.date <= a_end)
        df_alerts_chart = df_alerts_chart.loc[mask]

        # Group data by day
        df_alerts_chart['Date'] = df_alerts_chart['Timestamp'].dt.date
        alert_counts = df_alerts_chart.groupby('Date').size().reset_index(name='Alerts Triggered')
        
        # Fill in empty days with 0 so the line chart connects the dates correctly
        if a_start and a_end and a_start <= a_end:
            full_date_range = pd.date_range(start=a_start, end=a_end).date
            df_full_dates = pd.DataFrame({'Date': full_date_range})
            alert_counts = pd.merge(df_full_dates, alert_counts, on='Date', how='left').fillna({'Alerts Triggered': 0})
        
        # Render the Line Chart
        fig_alerts = px.line(alert_counts, x='Date', y='Alerts Triggered', color_discrete_sequence=["#8B2222"], markers=True)
        fig_alerts.update_traces(hovertemplate="<b>Date:</b> %{x}<br><b>Alerts Triggered:</b> %{y}<extra></extra>", line=dict(width=3), marker=dict(size=8))
        fig_alerts.update_xaxes(type='category') 
        
        fig_alerts = apply_chart_theme(fig_alerts, "Date", "Number of Alerts")
        st.plotly_chart(fig_alerts, use_container_width=True)

    else:
        st.info("No alerts have been triggered yet. The alert tracking log is currently empty.")