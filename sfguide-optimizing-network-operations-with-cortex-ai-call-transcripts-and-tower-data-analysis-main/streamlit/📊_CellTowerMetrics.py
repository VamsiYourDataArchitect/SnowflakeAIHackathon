import streamlit as st
import pandas as pd
import pydeck as pdk
import matplotlib.pyplot as plt
import json
from snowflake.snowpark.context import get_active_session
from datetime import datetime
import plotly.express as px
from snowflake.snowpark import Session
st.set_page_config(
    layout="wide", 
    initial_sidebar_state="expanded",
    page_title="Cell Tower Analytics & AI Assistant"
)

# Custom CSS for dark theme
st.markdown("""
<style>
/* =======================
   Main app background
   ======================= */
.stApp, [data-testid="stAppViewContainer"] {
    background-color: #010514 !important;
    color: #fafafa !important;
}

/* =======================
   Top-left app title
   ======================= */
[data-testid="stAppViewContainer"] header {
    color: #ffffff !important;
    font-weight: 800 !important;
    font-size: 28px !important;
    text-shadow: 0 0 10px rgba(255, 255, 255, 0.6);
}

/* =======================
   Sidebar background
   ======================= */
[data-testid="stSidebar"] {
    background-color: #010514 !important;
    border-right: 2px solid #4f46e5;
}

/* =======================
   Sidebar text & section headers
   ======================= */
[data-testid="stSidebar"] span, 
[data-testid="stSidebar"] label, 
[data-testid="stSidebar"] div[role="radiogroup"] > label {
    color: #ffffff !important;
    font-weight: 700 !important;
    text-shadow: 0 0 5px rgba(255, 255, 255, 0.5);
}

/* =======================
   Markdown & general text
   ======================= */
.stMarkdown, p, label {
    color: #fafafa !important;
}

/* =======================
   Headings in main content
   ======================= */
h1, h2, h3, h4, h5, h6 {
    color: #fafafa !important;
    text-shadow: 0 0 10px rgba(250, 250, 250, 0.5);
}

/* =======================
   Metric cards
   ======================= */
.metric-card {
    background: linear-gradient(135deg, #2a59de 0%, #651cd6 100%);
    padding: 20px;
    border-radius: 12px;
    border: 2px solid #1cebeb;
    box-shadow: 0 0 20px rgba(99, 102, 241, 0.4);
}
.metric-value {
    font-size: 48px;
    font-weight: bold;
    color: #fafafa;
    margin: 0;
    text-shadow: 0 0 10px rgba(250, 250, 250, 0.5);
}
.metric-label {
    font-size: 14px;
    color: #f0f018;
    margin-top: 5px;
    font-weight: 600;
}
.metric-change {
    font-size: 16px;
    color: #ed7b09;
    margin-top: 8px;
    font-weight: bold;
}

/* =======================
   Section titles in main content
   ======================= */
.section-title {
    color: #ffffff;
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 15px;
    text-shadow: 0 0 10px rgba(99, 102, 241, 0.3);
}

/* =======================
   Feedback cards
   ======================= */
.feedback-card {
    background: linear-gradient(135deg, #312e81 0%, #1e3a8a 100%);
    padding: 15px;
    border-radius: 8px;
    border-left: 4px solid #8b5cf6;
    margin-bottom: 10px;
    box-shadow: 0 0 15px rgba(139, 92, 246, 0.3);
}
.feedback-text {
    color: #f1f5f9;
    font-size: 14px;
    margin-bottom: 5px;
}
.feedback-time {
    color: #94a3b8;
    font-size: 12px;
}

/* =======================
   Metric value inside st.metric
   ======================= */
div[data-testid="stMetricValue"] {
    font-size: 32px;
    color: #ffffff !important;
}

/* =======================
   Dataframes dark theme
   ======================= */
.dataframe {
    background-color: #0f172a !important;
    color: #f1f5f9 !important;
    border: 1px solid #4f46e5;
}

/* =======================
   Chat messages dark
   ======================= */
.stChatMessage {
    background-color: #0f172a !important;
    border: 1px solid #4f46e5;
}
</style>
""", unsafe_allow_html=True)


# Get active session
# try:
#     session = get_active_session()
# except:
#     from snowflake.snowpark import Session
#     session = Session.builder.configs(st.connection("snowflake").raw_connection._conn._conn).create()


secrets = st.secrets["snowflake"]

@st.cache_resource
def get_database_session():
    return Session.builder.configs(secrets).create()

session = get_database_session()
session.query_tag = {"origin":"sf_sit", 
                     "name":"telco_opt_nw_ops", 
                     "version":{"major":1, "minor":0},
                     "attributes":{"is_quickstart":1, "source":"streamlit"}}
# Configuration
STAGE = "DATA"
FILE = 'semantic_model.yaml'

# Sidebar Navigation
st.sidebar.title("📊 Navigation")
page = st.sidebar.radio(
    "Select View", 
    ["🗺️ Network Overview", "📊 Customer Experience KPI","📊 Maintenance Analysis","🤖 AI Assistant"]
)


# Load tower data
@st.cache_data
def load_tower_data():
    tower_query = f"""
    SELECT
        cell_id,
        ROUND(cell_latitude, 2) AS cell_latitude,
        ROUND(cell_longitude, 2) AS cell_longitude,
        COUNT(*) AS total_calls,
        SUM(IFF(call_release_code = 0, 1, 0)) AS success_calls,
        SUM(IFF(call_release_code != 0, 1, 0)) AS failed_calls,
        ROUND((SUM(IFF(call_release_code != 0, 1, 0)) * 100.0 / COUNT(*)), 2) AS failure_rate
    FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
    GROUP BY cell_id, cell_latitude, cell_longitude;
    """
    data = session.sql(tower_query).to_pandas()
    if data.empty:
        st.warning("No data found for the selected date range.")
        st.stop()
    return data





# Load tower data
@st.cache_data
def load_tower_data_performance(date_filter_sql, MIN_CALLS_THRESHOLD, FAILURE_PCT_THRESHOLD):
    tower_query = f"""
    SELECT
        CELL_ID,
        ROUND(cell_latitude, 2) AS cell_latitude,
        ROUND(cell_longitude, 2) AS cell_longitude,
        COUNT(*) AS TOTAL_CALLS,
        SUM(CASE WHEN CALL_RELEASE_CODE <> 0 THEN 1 ELSE 0 END) AS FAILED_CALLS,
        SUM(CASE WHEN CALL_RELEASE_CODE = 0 THEN 1 ELSE 0 END) AS SUCCESS_CALLS,
        ROUND(
            100.0 * SUM(CASE WHEN CALL_RELEASE_CODE <> 0 THEN 1 ELSE 0 END) / COUNT(*),
            2
        ) AS FAILURE_RATE
    FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
    WHERE {date_filter_sql}
    GROUP BY CELL_ID, cell_latitude, cell_longitude
    HAVING COUNT(*) >= {MIN_CALLS_THRESHOLD}
       AND ROUND(
           100.0 * SUM(CASE WHEN CALL_RELEASE_CODE <> 0 THEN 1 ELSE 0 END) / COUNT(*),
           2
       ) > {FAILURE_PCT_THRESHOLD}
    """
    
    data = session.sql(tower_query).to_pandas()

    if data.empty:
        st.warning("No data found for the selected filters.")
        st.stop()

    return data

    
#Dynamic max and min calls for cell tower table
@st.cache_data
def get_call_volume_bounds(date_filter_sql):
        q = f"""
        SELECT
            MIN(numberofcalls) AS min_calls,
            MAX(numberofcalls) AS max_calls
        FROM (
            SELECT
                cell_id,
                COUNT(cell_id) AS numberofcalls
            FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.DT_CELL_TOWER_NETWORK_HEALTH
            WHERE {date_filter_sql}
            GROUP BY cell_id
        );
        """
        return session.sql(q).to_pandas().iloc[0]



def get_color(fail_rate):
    if fail_rate >= 90:
        return [139, 92, 246, 230]  # Purple
    elif fail_rate >= 60:
        return [59, 130, 246, 230]  # Blue
    else:
        return [56, 189, 248, 230]  # Cyan

# ==================== NETWORK OVERVIEW PAGE ====================
if page == "🗺️ Network Overview":
    st.title("🗼 Cell Tower Performance: Network Overview")
    st.sidebar.header("Filters")

    date_range_query = """SELECT
                                MIN(EVENT_DATE) AS min_date,
                                MAX(EVENT_DATE) AS max_date
                            FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.DT_CELL_TOWER_NETWORK_HEALTH;
                            """

    date_range = session.sql(date_range_query).to_pandas()

    min_date = date_range["MIN_DATE"][0]
    max_date = date_range["MAX_DATE"][0]

    st.sidebar.header("Date Range")

    date_mode = st.sidebar.selectbox(
        "Select Date Range",
        ["Custom", "Last Day", "Last 7 Days", "Last Month"]
    )

    anchor_date = pd.to_datetime(max_date)

    if date_mode == "Last Day":
        start_date = anchor_date
        end_date = anchor_date

    elif date_mode == "Last 7 Days":
        start_date = anchor_date - pd.Timedelta(days=6)
        end_date = anchor_date

    elif date_mode == "Last Month":
        start_date = anchor_date - pd.Timedelta(days=29)
        end_date = anchor_date

    else:
        # Custom Date Picker (also bounded by data availability)
        start_date = st.sidebar.date_input(
            "Start Date",
            value=min_date,
            min_value=min_date,
            max_value=max_date
        )

        end_date = st.sidebar.date_input(
            "End Date",
            value=max_date,
            min_value=min_date,
            max_value=max_date
        )


    st.caption(f"Data range: {start_date} → {end_date}")


    if start_date > end_date:
            st.error("Start Date cannot be after End Date.")
            st.stop()

    date_filter_sql = f"event_date BETWEEN '{start_date}' AND '{end_date}'"

    st.divider()
    
    bounds = get_call_volume_bounds(date_filter_sql)
    
    st.sidebar.subheader("🚨 Risk Thresholds")
    MIN_CALLS_THRESHOLD = st.sidebar.slider(
        "Minimum Calls per Cell",
        min_value=int(bounds["MIN_CALLS"]),
        max_value=int(bounds["MAX_CALLS"]),
        value=int(bounds["MIN_CALLS"]),
        step=max(1, int((bounds["MAX_CALLS"] - bounds["MIN_CALLS"]) / 50)),
        help="Cells with total calls greater than this value"
        )
    
    FAILURE_PCT_THRESHOLD = st.sidebar.slider(
		"Failure Rate Threshold (%)",
		min_value=10,
		max_value=100,
		value=80,
		step=5,
		help="Cells with failure rate greater than this percentage"
		)

    data = load_tower_data_performance(
    date_filter_sql,
    MIN_CALLS_THRESHOLD,
    FAILURE_PCT_THRESHOLD)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #ebe8e8;">{len(data)}</div>
            <div class="metric-label">Total Cell Towers</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        avg_failure = data['FAILURE_RATE'].mean()
        delta_color = "#26f51b" if avg_failure < 50 else "#f87171"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #ebe8e8;">{avg_failure:.2f}%</div>
            <div class="metric-label">Avg Failure Rate</div>
            <div class="metric-change" style="color: {delta_color};">
                {"▼" if avg_failure < 50 else "▲"} {abs(avg_failure - 50):.2f}%
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        critical_towers = len(data[data['FAILURE_RATE'] >= 90])
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #ebe8e8;">{critical_towers}</div>
            <div class="metric-label">Critical Towers</div>
            <div class="metric-change" style="color: #fbbf24;">
                {(critical_towers/len(data)*100):.1f}% of total
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        total_calls = data['TOTAL_CALLS'].sum()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color: #ebe8e8;">{total_calls:,}</div>
            <div class="metric-label">Total Calls Processed</div>
        </div>
        """, unsafe_allow_html=True)

    
    
    failure_pie_df = session.sql(f"""
        SELECT
            CAUSE_CODE_SHORT_DESCRIPTION,
            ROUND(
                100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
                2
            ) AS FAILURE_PERCENTAGE
        FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
        WHERE CALL_RELEASE_CODE <> 0
        AND {date_filter_sql}
        GROUP BY CAUSE_CODE_SHORT_DESCRIPTION
        ORDER BY FAILURE_PERCENTAGE DESC
        LIMIT 5
    """).to_pandas()
    
    if not failure_pie_df.empty:
    
        # Create legend labels with percentage
        failure_pie_df["LEGEND_LABEL"] = (
            failure_pie_df["CAUSE_CODE_SHORT_DESCRIPTION"]
            + " (" + failure_pie_df["FAILURE_PERCENTAGE"].astype(str) + "%)"
        )
    
        fig = px.pie(
            failure_pie_df,
            names="LEGEND_LABEL",     # Use custom labels for legend
            values="FAILURE_PERCENTAGE",
            title="Top 5 Failure Causes (Percentage)",
            hole=0.4
        )
    
        # Hide text on slices
        fig.update_traces(textinfo="none")
    
        # Layout for dark background and visible legend
        fig.update_layout(
            paper_bgcolor="black",    # Entire canvas
            plot_bgcolor="black",     # Plot area
            font=dict(color="white", size=14),  # Legend and title text
            legend=dict(
                title="Failure Cause(Top 5)",
                title_font=dict(color="white", size=14),
                font=dict(color="white", size=12),
                orientation="v",
                x=1.02,
                y=0.5,
                bgcolor="rgba(0,0,0,0)",  # Transparent legend background
                bordercolor="white",
                borderwidth=1
            ),
            height=450
        )
    
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No failure data available for the selected date range.")
    

    
   
    

    data['COLOR'] = data['FAILURE_RATE'].apply(get_color)
    # Map Section
    st.subheader("📍 Geographic Failure Rate Distribution")
    
    col1, col2, col3, col4 = st.columns([1, 1, 1, 3])
    with col1:
        st.markdown("💠 **Cyan - Good**")
        st.caption("Low failure rate")
    with col2:
        st.markdown("🔵 **Blue - Medium**")
        st.caption("Medium failure rate")
    with col3:
        st.markdown("🟣 **Purple - Critical**")
        st.caption("High failure rate")
    with col4:
        st.markdown("")
    
    st.markdown("")
    
    # Get center point for map
    center_lat = float(data['CELL_LATITUDE'].mean())
    center_lon = float(data['CELL_LONGITUDE'].mean())
    view_state = pdk.ViewState(
        latitude=center_lat,
        longitude=center_lon,
        zoom=7,
        pitch=35,
    )
    
    # Create Grid Layer with 3-color scheme
    grid_layer = pdk.Layer(
        "GridLayer",
        id="cell_grid",
        data=data,
        get_position=["CELL_LONGITUDE", "CELL_LATITUDE"],
        get_color_weight="FAILURE_RATE",
        get_elevation_weight="FAILURE_RATE",
        color_range=[
            [34, 211, 238],    # Cyan - Low failure (good)
            [59, 130, 246],    # Blue - Medium failure
            [139, 92, 246]     # Purple - High failure (critical)
        ],
        cell_size=2000,
        elevation_scale=20,
        elevation_range=[0, 3000],
        extruded=True,
        pickable=True,
        auto_highlight=True,
        coverage=1,
        opacity=0.8,
    )
    
    tooltip = {
        "html": "<b>Cell Tower</b><br/>Avg Failure Rate: <b style='color:#f87171'>{colorValue} %</b>",
        "style": {
            "backgroundColor": "rgba(15, 23, 42, 0.95)",
            "color": "#ffffff",
            "fontSize": "13px",
            "padding": "12px",
            "borderRadius": "8px",
            "border": "2px solid #8b5cf6",
            "boxShadow": "0 0 20px rgba(139, 92, 246, 0.6)"
        }
    }
    
    st.pydeck_chart(
        pdk.Deck(
            layers=[grid_layer],
            initial_view_state=view_state,
            tooltip=tooltip,
            
        ),
        use_container_width=True,
        height=650
    )
    
    st.caption("💡 Explore the 3D map to visualize cell tower performance across regions")



    # =========================================================
    # ADVANCED NETWORK & CX ANALYTICS (DASHBOARD STYLE)
    # =========================================================

    st.markdown("## 🚀 Advanced Network & CX Analytics")
    st.caption("Deep-dive operational, customer, and quality insights")

    # ---------------------------------------------------------
    # TOP KPI STRIP
    # ---------------------------------------------------------
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    summary_query = f"""
    SELECT
        COUNT(DISTINCT CELL_ID) AS total_cells,
        COUNT(*) AS total_calls,
        ROUND(100.0 * SUM(CASE WHEN CALL_RELEASE_CODE != 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate,
        ROUND(AVG(PM_PDCP_LAT_TIME_DL), 2) AS avg_latency
    FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
    WHERE {date_filter_sql};
    """
    summary = session.sql(summary_query).to_pandas().iloc[0]

    with kpi1:
        st.metric("📡Total Cells Monitored", f"{int(summary['TOTAL_CELLS'])}")

    with kpi2:
        st.metric("📞 Total Calls", f"{int(summary['TOTAL_CALLS']):,}")

    with kpi3:
        st.metric("❌ Total  Failure Rate", f"{summary['FAILURE_RATE']}%")

    with kpi4:
        st.metric("⏱️ Avg DL Latency", f"{summary['AVG_LATENCY']} ms")
		
    # ---------------------------------------------------------
    # TABS
    # ---------------------------------------------------------
    tab_kpi, tab_worst, tab_vendor, tab_time, tab_cx, tab_support, tab_quality = st.tabs([
        "📈 Daily KPIs",
        "🔥 Worst Towers",
        "🏭 Vendor Health",
        "⏰ Hourly Reliability",
        "👥 Customer Impact",
        "🎫 Support Ops",
        "📶 Quality Metrics"
    ])

    # ---------------------------------------------------------
    # DAILY KPI TRENDS
    # ---------------------------------------------------------
    with tab_kpi:
        daily = session.sql(f"""
        SELECT
            EVENT_DATE,
            ROUND(100.0 * SUM(CASE WHEN CALL_RELEASE_CODE = 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate,
            ROUND(100.0 * SUM(CASE WHEN CALL_RELEASE_CODE != 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate
        FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
        WHERE {date_filter_sql}
        GROUP BY EVENT_DATE
        ORDER BY EVENT_DATE;
        """).to_pandas()

        fig = px.line(
            daily,
            x="EVENT_DATE",
            y=["SUCCESS_RATE", "FAILURE_RATE"],
            markers=True,
            title="Total Daily Call Success vs Failure Rate",
            color_discrete_map={
                "SUCCESS_RATE": "#22d3ee",
                "FAILURE_RATE": "#f87171"
            }
        )
        fig.update_layout(template="plotly_dark", height=420)
        st.plotly_chart(fig, use_container_width=True)


	# ---------------------------------------------------------
	# CELL SELECTION DROPDOWN
	# ---------------------------------------------------------
    # ---------------------------------------------------------
    # WORST TOWERS TAB
    # ---------------------------------------------------------
    with tab_worst:

        # ---------------------------------------------
        # CELL SELECTION DROPDOWN
        # ---------------------------------------------
        cell_options = session.sql(f"""
            SELECT
                CELL_ID,
                COUNT(*) AS TOTAL_CALLS,
                SUM(CASE WHEN CALL_RELEASE_CODE <> 0 THEN 1 ELSE 0 END) AS FAILED_CALLS,
                ROUND(
                    100.0 * SUM(CASE WHEN CALL_RELEASE_CODE <> 0 THEN 1 ELSE 0 END) / COUNT(*),
                    2
                ) AS FAILURE_PERCENTAGE
            FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
            WHERE {date_filter_sql}
            GROUP BY CELL_ID
            HAVING COUNT(*) >= {MIN_CALLS_THRESHOLD}
               AND ROUND(
                   100.0 * SUM(CASE WHEN CALL_RELEASE_CODE <> 0 THEN 1 ELSE 0 END) / COUNT(*),
                   2
               ) > {FAILURE_PCT_THRESHOLD}
            ORDER BY FAILURE_PERCENTAGE DESC;
        """).to_pandas()
    
        selected_cell = st.selectbox(
            "Select a Cell Tower to Explore",
            options=cell_options["CELL_ID"].tolist()
        )
    
        # ---------------------------------------------
        # SUBTABS
        # ---------------------------------------------
        subtab_trend, subtab_category = st.tabs([
            "📅 Daily Failure Trend",
            "📊 Failure Category Breakdown"
        ])
    
        # ---------------------------------------------
        # SUBTAB 1: DAILY FAILURE TREND
        # ---------------------------------------------
        with subtab_trend:
    
            daily_failures = session.sql(f"""
                                WITH top_causes AS (
                                    SELECT
                                        CAUSE_CODE_SHORT_DESCRIPTION
                                    FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
                                    WHERE CELL_ID = {selected_cell}
                                      AND CALL_RELEASE_CODE <> 0
                                      AND {date_filter_sql}
                                    GROUP BY CAUSE_CODE_SHORT_DESCRIPTION
                                    ORDER BY COUNT(*) DESC
                                    LIMIT 5
                                )
                                SELECT
                                    EVENT_DATE,
                                    CAUSE_CODE_SHORT_DESCRIPTION,
                                    COUNT(*) AS FAILED_CALLS
                                FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
                                WHERE CELL_ID = {selected_cell}
                                  AND CALL_RELEASE_CODE <> 0
                                  AND {date_filter_sql}
                                  AND CAUSE_CODE_SHORT_DESCRIPTION IN (SELECT CAUSE_CODE_SHORT_DESCRIPTION FROM top_causes)
                                GROUP BY EVENT_DATE, CAUSE_CODE_SHORT_DESCRIPTION
                                ORDER BY EVENT_DATE;
                            """).to_pandas()

    
            if not daily_failures.empty:
                fig = px.bar(
                    daily_failures,
                    x="EVENT_DATE",
                    y="FAILED_CALLS",
                    color="CAUSE_CODE_SHORT_DESCRIPTION",
                    title="Daily Failed Calls Trend by Cause",
                    labels={
                        "EVENT_DATE": "Date",
                        "FAILED_CALLS": "Failed Calls",
                        "CAUSE_CODE_SHORT_DESCRIPTION": "Failure Cause"
                    }
                )
    
                fig.update_layout(
                    barmode="stack",
                    template="plotly_dark",
                    height=500
                )
    
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No daily failure data available for this cell.")
    
        # ---------------------------------------------
        # SUBTAB 2: CATEGORY-WISE FAILURE BREAKDOWN
        # ---------------------------------------------
        with subtab_category:
    
            category_failures = session.sql(f"""
                                    SELECT
                                        CAUSE_CODE_SHORT_DESCRIPTION,
                                        COUNT(*) AS TOTAL_FAILED_CALLS,
                                        ROUND(
                                            100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
                                            2
                                        ) AS FAILURE_PERCENTAGE
                                    FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
                                    WHERE CELL_ID = {selected_cell}
                                      AND CALL_RELEASE_CODE <> 0
                                      AND {date_filter_sql}
                                    GROUP BY CAUSE_CODE_SHORT_DESCRIPTION
                                    ORDER BY TOTAL_FAILED_CALLS DESC
                                    LIMIT 5;
                                """).to_pandas()

    
            if not category_failures.empty:
                fig = px.bar(
                    category_failures,
                    x="FAILURE_PERCENTAGE",
                    y="CAUSE_CODE_SHORT_DESCRIPTION",
                    orientation="h",
                    text="FAILURE_PERCENTAGE",
                    title="Failure Distribution by Category",
                    labels={
                        "FAILURE_PERCENTAGE": "Failure %",
                        "CAUSE_CODE_SHORT_DESCRIPTION": "Failure Cause"
                    }
                )
    
                fig.update_traces(
                    texttemplate="%{text}%",
                    textposition="outside"
                )
    
                fig.update_layout(
                    template="plotly_dark",
                    height=500,
                    yaxis=dict(categoryorder="total ascending")
                )
    
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No category-wise failure data available.")
                
    # ---------------------------------------------------------
    # VENDOR COMPARISON
    # ---------------------------------------------------------
    with tab_vendor:
        vendor = session.sql(f"""
        SELECT
            VENDOR_NAME,
            ROUND(100.0 * SUM(CASE WHEN CALL_RELEASE_CODE != 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate
        FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
        WHERE {date_filter_sql}
        GROUP BY VENDOR_NAME
        ORDER BY failure_rate DESC;
        """).to_pandas()

        fig = px.bar(
            vendor,
            x="VENDOR_NAME",
            y="FAILURE_RATE",
            title="Failure Rate by Vendor",
            color="FAILURE_RATE",
            color_continuous_scale="Purples"
        )
        fig.update_layout(template="plotly_dark", height=420)
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------------
    # HOURLY RELIABILITY
    # ---------------------------------------------------------
    with tab_time:
        hour = session.sql(f"""
        SELECT
            EXTRACT(HOUR FROM EVENT_DTTM) AS hour,
            ROUND(100.0 * SUM(CASE WHEN CALL_RELEASE_CODE != 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate
        FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
        WHERE {date_filter_sql}
        GROUP BY hour
        ORDER BY hour;
        """).to_pandas()

        fig = px.area(
            hour,
            x="HOUR",
            y="FAILURE_RATE",
            title="Failure Rate by Hour of Day",
            color_discrete_sequence=["#6366f1"]
        )
        fig.update_layout(template="plotly_dark", height=420)
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------------
    # CUSTOMER IMPACT
    # ---------------------------------------------------------
    with tab_cx:
        cx = session.sql(f"""
        SELECT
            STATUS AS loyalty_tier,
            ROUND(100.0 * SUM(CASE WHEN CALL_RELEASE_CODE != 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate
        FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS ct
        JOIN TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CUSTOMER_LOYALTY_ODS cl
            ON ct.MSISDN = cl.PHONE_NUMBER
        WHERE {date_filter_sql}
        GROUP BY STATUS
        ORDER BY failure_rate DESC;
        """).to_pandas()

        fig = px.bar(
            cx,
            x="LOYALTY_TIER",
            y="FAILURE_RATE",
            title="Failure Exposure by Loyalty Tier",
            color="FAILURE_RATE",
            color_continuous_scale="Teal"
        )
        fig.update_layout(template="plotly_dark", height=420)
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------------
    # SUPPORT OPS
    # ---------------------------------------------------------
    with tab_support:
        svc = session.sql("""
        SELECT SERVICE_TYPE, COUNT(*) AS tickets
        FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.SUPPORT_TICKETS_ODS
        GROUP BY SERVICE_TYPE
        ORDER BY tickets DESC;
        """).to_pandas()

        fig = px.pie(
            svc,
            names="SERVICE_TYPE",
            values="TICKETS",
            title="Support Ticket Distribution"
        )
        fig.update_layout(template="plotly_dark", height=420)
        st.plotly_chart(fig, use_container_width=True)

    # ---------------------------------------------------------
    # QUALITY METRICS
    # ---------------------------------------------------------
    with tab_quality:
        latency = session.sql("""
        SELECT
            CASE
                WHEN PM_PDCP_LAT_TIME_DL < 20 THEN 'LT 20ms'
                WHEN PM_PDCP_LAT_TIME_DL < 50 THEN '20–50ms'
                WHEN PM_PDCP_LAT_TIME_DL < 100 THEN '50–100ms'
                ELSE '100ms+'
            END AS latency_bucket,
            ROUND(100.0 * SUM(CASE WHEN CALL_RELEASE_CODE != 0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate
        FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
        GROUP BY latency_bucket
        ORDER BY failure_rate DESC;
        """).to_pandas()

        fig = px.bar(
            latency,
            x="LATENCY_BUCKET",
            y="FAILURE_RATE",
            title="Failure Rate vs Latency Bucket",
            color="FAILURE_RATE",
            color_continuous_scale="Inferno"
        )
        fig.update_layout(template="plotly_dark", height=420)
        st.plotly_chart(fig, use_container_width=True)


# ==================== CUSTOMER EXPERIENCE KPI PAGE ====================
elif page == "📊 Customer Experience KPI":
    st.title("📊 Customer Experience KPI Dashboard")
    data = load_tower_data()
    # Top Row - Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_success = 100 - data['FAILURE_RATE'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">This Week</div>
            <div class="metric-value">{avg_success:.0f}%</div>
            <div class="metric-label">CSAT Score</div>
            <div class="metric-change">▼ {data['FAILURE_RATE'].mean():.0f}% vs. yesterday</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        @st.cache_data
        def get_ticket_count():
            try:
                result = session.sql("""
                    SELECT COUNT(*) as count 
                    FROM TELCO_NETWORK_OPTIMIZATION_PROD.RAW.SUPPORT_TICKETS
                """).to_pandas()
                return result['COUNT'].values[0]
            except:
                return 5000
        
        total_tickets = get_ticket_count()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{int(total_tickets/1000)}m</div>
            <div class="metric-label">First Response Time</div>
            <div class="metric-change">▼ 43%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        avg_resolution = 39
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{avg_resolution}m</div>
            <div class="metric-label">Avg. Resolution Time</div>
            <div class="metric-change">▼ 29%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        critical_towers = len(data[data['FAILURE_RATE'] >= 70])
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{critical_towers}</div>
            <div class="metric-label">Critical Cells</div>
            <div class="metric-change">Needs attention</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Charts Row
    col1, col2, col3 = st.columns([2, 2, 1.5])
    
    with col1:
        st.markdown('<p class="section-title">Tickets by Priority - This Week</p>', unsafe_allow_html=True)
        
        @st.cache_data
        def get_priority_data():
            query = """
                WITH cell_priorities AS (
                    SELECT 
                        cell_id,
                        ROUND((SUM(CASE WHEN call_release_code != 0 THEN 1 ELSE 0 END) * 100.0 / COUNT(*)), 2) as failure_rate
                    FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.CELL_TOWER_ODS
                    GROUP BY cell_id
                )
                SELECT 
                    CASE 
                        WHEN failure_rate >= 70 THEN 'Critical'
                        WHEN failure_rate >= 50 THEN 'High'
                        WHEN failure_rate >= 30 THEN 'Medium'
                        ELSE 'Low'
                    END as priority,
                    COUNT(*) as count
                FROM cell_priorities
                GROUP BY 
                    CASE 
                        WHEN failure_rate >= 70 THEN 'Critical'
                        WHEN failure_rate >= 50 THEN 'High'
                        WHEN failure_rate >= 30 THEN 'Medium'
                        ELSE 'Low'
                    END
                ORDER BY 
                    CASE 
                        WHEN priority = 'Critical' THEN 1 
                        WHEN priority = 'High' THEN 2 
                        WHEN priority = 'Medium' THEN 3 
                        ELSE 4 
                    END
            """
            return session.sql(query).to_pandas()
        
        priority_data = get_priority_data()
        
        fig, ax = plt.subplots(figsize=(8, 4), facecolor='#1e1332')
        ax.set_facecolor('#1e1332')
        
        colors = {'Critical': '#8b5cf6', 'High': '#6366f1', 'Medium': '#3b82f6', 'Low': '#22d3ee'}
        bar_colors = [colors.get(p, '#38bdf8') for p in priority_data['PRIORITY']]
        
        bars = ax.barh(priority_data['PRIORITY'], priority_data['COUNT'], color=bar_colors, height=0.6, edgecolor='white', linewidth=1.5)
        
        for bar in bars:
            width = bar.get_width()
            ax.text(width + 1, bar.get_y() + bar.get_height()/2, 
                   f'{int(width)}', 
                   ha='left', va='center', color='#e9d5ff', fontsize=11, fontweight='bold')
        
        ax.set_xlabel('Number of Incidents', color='#c4b5fd', fontsize=10)
        ax.tick_params(colors='#c4b5fd', labelsize=9)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#4c1d95')
        ax.spines['bottom'].set_color('#4c1d95')
        ax.grid(axis='x', alpha=0.2, color='#4c1d95')
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.markdown('<p class="section-title">Support Tickets - This Week</p>', unsafe_allow_html=True)
        
        dates = pd.date_range(end=datetime.now(), periods=7, freq='D')
        received = [320, 280, 290, 380, 280, 200, 290]
        solved = [310, 270, 240, 360, 250, 170, 260]
        
        fig, ax = plt.subplots(figsize=(8, 4), facecolor='#020617')
        ax.set_facecolor('#020617')
        
        ax.plot(dates, received, color='#3b82f6', linewidth=3, label='Received', marker='o', markersize=6)
        ax.plot(dates, solved, color='#fbbf24', linewidth=3, label='Solved', marker='o', markersize=6)
        
        ax.fill_between(dates, received, alpha=0.3, color='#3b82f6')
        ax.fill_between(dates, solved, alpha=0.3, color='#fbbf24')
        
        ax.set_ylabel('Tickets', color='#ffffff', fontsize=11, fontweight='bold')
        ax.tick_params(colors='#ffffff', labelsize=9)
        ax.legend(loc='upper right', frameon=False, fontsize=10, labelcolor='#ffffff')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_color('#6366f1')
        ax.spines['bottom'].set_color('#6366f1')
        ax.grid(alpha=0.3, color='#6366f1')
        
        ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%d %b'))
        plt.xticks(rotation=0)
        plt.tight_layout()
        st.pyplot(fig)
    
    with col3:
        st.markdown('<p class="section-title">Customer Feedback</p>', unsafe_allow_html=True)
        
        feedback_messages = [
            "Service quality improved significantly!",
            "Much better connection today",
            "Issue resolved quickly, thanks!",
            "Network speed is excellent now",
            "Very satisfied with the support"
        ]
        
        times = ["5 minutes ago", "12 minutes ago", "18 minutes ago", "25 minutes ago", "32 minutes ago"]
        
        for msg, time in zip(feedback_messages, times):
            st.markdown(f"""
            <div class="feedback-card">
                <div class="feedback-text">👍 {msg}</div>
                <div class="feedback-time">{time}</div>
            </div>
            """, unsafe_allow_html=True)
    # Charts Row
    col1, col2, col3 = st.columns([2, 2, 1.5])
    
    with col1:
        df = session.table("TELCO_NETWORK_OPTIMIZATION_PROD.BRONZE.sentiment_analysis_results")

    # Convert to Pandas and visualize
        df_pandas = df.to_pandas()

        st.title("Sentiment Analysis Dashboard")
        sentiment_counts = df_pandas['SENTIMENT'].value_counts()
        fig = px.bar(sentiment_counts)
        st.plotly_chart(fig, use_container_width=True)




# ==================== MAINTENANCE ANALYSIS PAGE ====================


elif page == "📊 Maintenance Analysis":

    st.title("📡 Predictive Maintenance Scheduling")
    st.caption("Enterprise Network Health & Proactive Operations")

    # -----------------------------------------
    # Load Data
    # -----------------------------------------
    query = """
    SELECT
        CELL_ID,
        HOUR_TS,
        COALESCE(AVG_PRB_DL, 0) AS AVG_PRB_DL,
        COALESCE(AVG_PRB_UL, 0) AS AVG_PRB_UL,
        COALESCE(AVG_LAT_DL, 0) AS AVG_LAT_DL,
        COALESCE(AVG_LAT_UL, 0) AS AVG_LAT_UL,
        COALESCE(AVG_THP_DL, 0) AS AVG_THP_DL,
        COALESCE(ABNORMAL_RELEASES, 0) AS ABNORMAL_RELEASES,
        COALESCE(RRC_SUCCESS_RATE, 1) AS RRC_SUCCESS_RATE,

        CASE
            WHEN COALESCE(ABNORMAL_RELEASES, 0) > 50
              OR (COALESCE(AVG_PRB_DL, 0) > 90 AND COALESCE(AVG_LAT_DL, 0) > 2500)
            THEN 'CRITICAL – Immediate'

            WHEN COALESCE(ABNORMAL_RELEASES, 0) BETWEEN 20 AND 50
              OR (COALESCE(AVG_PRB_DL, 0) > 80 AND COALESCE(AVG_LAT_DL, 0) > 1800)
            THEN 'HIGH – 24 Hours'

            WHEN COALESCE(ABNORMAL_RELEASES, 0) BETWEEN 10 AND 20
              OR COALESCE(AVG_PRB_DL, 0) > 70
            THEN 'MEDIUM – 72 Hours'

            ELSE 'LOW'
        END AS MAINTENANCE_PRIORITY

    FROM TELCO_NETWORK_OPTIMIZATION_PROD.GOLD.DT_CELL_TOWER_FEATURES
    WHERE MAINTENANCE_PRIORITY <> 'LOW'
    ORDER BY HOUR_TS DESC
    LIMIT 100000
    """

    df = session.sql(query).to_pandas()

    # -----------------------------------------
    # Sidebar Filters (USES SAME SIDEBAR)
    # -----------------------------------------
    st.sidebar.header("🔧 Maintenance Filters")

    priority = st.sidebar.multiselect(
        "Maintenance Priority",
        df["MAINTENANCE_PRIORITY"].unique(),
        default=df["MAINTENANCE_PRIORITY"].unique()
    )

    cells = st.sidebar.multiselect(
        "Cell ID",
        df["CELL_ID"].unique()
    )

    if priority:
        df = df[df["MAINTENANCE_PRIORITY"].isin(priority)]

    if cells:
        df = df[df["CELL_ID"].isin(cells)]

    # -----------------------------------------
    # KPI CARDS
    # -----------------------------------------
    c1, c2, c3, c4 = st.columns(4)

    c1.metric("🚨 Critical", df[df.MAINTENANCE_PRIORITY.str.contains("CRITICAL")].CELL_ID.nunique())
    c2.metric("⚠️ High (24h)", df[df.MAINTENANCE_PRIORITY.str.contains("HIGH")].CELL_ID.nunique())
    c3.metric("🟡 Medium (72h)", df[df.MAINTENANCE_PRIORITY.str.contains("MEDIUM")].CELL_ID.nunique())
    c4.metric("🟢 Healthy", 0)

    st.divider()

    # -----------------------------------------
    # Priority Distribution
    # -----------------------------------------


    priority_df = df.groupby("MAINTENANCE_PRIORITY")["CELL_ID"].nunique().reset_index()

    fig1 = px.pie(
        priority_df,
        names="MAINTENANCE_PRIORITY",
        values="CELL_ID",
        hole=0.45,
        title="Maintenance Priority Distribution"
    )

    st.plotly_chart(fig1, use_container_width=True)

    # -----------------------------------------
    # Maintenance Reasons
    # -----------------------------------------
    st.subheader("🧠 Why Cells Need Maintenance")

    def maintenance_reason(row):
        if row["ABNORMAL_RELEASES"] > 50:
            return "High Abnormal Releases"
        elif row["AVG_PRB_DL"] > 90 and row["AVG_LAT_DL"] > 2500:
            return "Severe Congestion & High Latency"
        elif row["ABNORMAL_RELEASES"] >= 20:
            return "Moderate Abnormal Releases"
        elif row["AVG_PRB_DL"] > 80 and row["AVG_LAT_DL"] > 1800:
            return "Congestion with Latency"
        elif row["AVG_PRB_DL"] > 70:
            return "Rising Load"
        else:
            return "Other"

    df["MAINTENANCE_REASON"] = df.apply(maintenance_reason, axis=1)

    reason_df = (
        df.groupby(["MAINTENANCE_PRIORITY", "MAINTENANCE_REASON"])
          .CELL_ID.nunique()
          .reset_index(name="CELL_COUNT")
    )

    reason_df["PERCENT"] = (
        reason_df["CELL_COUNT"] /
        reason_df.groupby("MAINTENANCE_PRIORITY")["CELL_COUNT"].transform("sum")
    ) * 100

    left_col, right_col = st.columns(2)

    fig_reason = px.bar(
        reason_df,
        x="PERCENT",
        y="MAINTENANCE_REASON",
        color="MAINTENANCE_PRIORITY",
        orientation="h",
        text=reason_df["PERCENT"].round(1).astype(str) + "%",
        title="Reasons Behind Maintenance Priority"
    )

    left_col.plotly_chart(fig_reason, use_container_width=True)

    fig2 = px.scatter(
        df,
        x="AVG_PRB_DL",
        y="AVG_LAT_DL",
        size="ABNORMAL_RELEASES",
        color="MAINTENANCE_PRIORITY",
        hover_data=["CELL_ID", "MAINTENANCE_REASON"],
        title="Network Stress Map – Load vs Latency",
        size_max=40
    )

    right_col.plotly_chart(fig2, use_container_width=True)

    # -----------------------------------------
    # Degradation Trend
    # -----------------------------------------
    st.divider()
    selected_cell = st.selectbox("Select Cell for Trend Analysis", df["CELL_ID"].unique())

    trend = df[df["CELL_ID"] == selected_cell].sort_values("HOUR_TS")

    fig3 = px.line(
        trend,
        x="HOUR_TS",
        y=["AVG_PRB_DL", "AVG_LAT_DL"],
        markers=True,
        title=f"Performance Degradation – Cell {selected_cell}"
    )

    st.plotly_chart(fig3, use_container_width=True)

    # -----------------------------------------
    # Action Table
    # -----------------------------------------
    st.subheader("📋 Maintenance Action Plan")

    st.dataframe(
        df.sort_values("MAINTENANCE_PRIORITY"),
        use_container_width=True,
        height=400
    )

    st.caption("Powered by Snowflake | Predictive Network Intelligence")



# ==================== AI ASSISTANT PAGE ====================
elif page == "🤖 AI Assistant":

    st.title("🤖 Cell Tower SQL Chatbot")

    # --------------------------------------------------
    # SESSION STATE INIT (CRITICAL)
    # --------------------------------------------------
    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "What SQL query do you want to run?",
            }
        ]

    # --------------------------------------------------
    # CLEAR HISTORY
    # --------------------------------------------------
    col1, col2 = st.columns([14, 2])
    with col2:
        if st.button("Clear History"):
            st.session_state.messages = st.session_state.messages[:1]
            st.rerun()

    # --------------------------------------------------
    # DISPLAY HISTORY
    # --------------------------------------------------
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # --------------------------------------------------
    # HELPER TO RUN SQL
    # --------------------------------------------------
    def run_query(sql_stmt):
        """Execute SQL query and return a DataFrame or error message"""
        try:
            df = pd.read_sql(sql_stmt, session.connection)
            return df
        except Exception as e:
            return f"Error executing query: {e}"

    # --------------------------------------------------
    # CHAT INPUT
    # --------------------------------------------------
    if question := st.chat_input("Enter your SQL SELECT query:"):
        st.session_state.messages.append({"role": "user", "content": question})

        with st.chat_message("assistant"):
            if question.strip().lower().startswith("select"):
                with st.spinner("Running SQL query..."):
                    result = run_query(question)
                    if isinstance(result, str):  # Error
                        st.error(result)
                        response_text = result
                    else:
                        st.dataframe(result)
                        response_text = "Query executed successfully. Results shown above."
            else:
                response_text = "I can only execute SQL SELECT queries. Please enter a valid query."
                st.warning(response_text)

            st.markdown(response_text)

        st.session_state.messages.append({"role": "assistant", "content": response_text})
        st.rerun()


# Footer
st.sidebar.divider()
st.sidebar.markdown("### About")
st.sidebar.info("This application provides comprehensive analytics for cell tower performance and an AI-powered assistant.")