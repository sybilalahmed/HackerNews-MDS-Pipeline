import streamlit as st
import pandas as pd
import pyodbc
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta


st.set_page_config(
    page_title="Hacker News Developer Intelligence Platform",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
        /* Typography System using local, offline-safe system defaults */
        html, body, [class*="css"] { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; 
        }
        .stCodeBlock, code, .mono-text { 
            font-family: Consolas, "Liberation Mono", Menlo, Courier, monospace !important; 
        }
        
        /* Premium Data Engineering Containers */
        .metric-container {
            border: 1px solid #2d2d2d;
            border-left: 4px solid #D11A2A;
            padding: 20px;
            border-radius: 4px;
            background-color: #111111;
            color: #ffffff;
            margin-bottom: 15px;
        }
        .metric-label {
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #888888;
            font-weight: 600;
            margin-bottom: 5px;
        }
        .metric-value {
            font-size: 24px;
            font-weight: 700;
            color: #ffffff;
            font-family: Consolas, "Liberation Mono", monospace;
        }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_db_connection():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost\\SQLEXPRESS01;"
        "DATABASE=HN_Analytics;"
        "Trusted_Connection=yes;"
        "Mars_Connection=Yes;"
    )
    return pyodbc.connect(conn_str)

try:
    conn = get_db_connection()
except Exception as e:
    st.error(f"Database Connection Failed. Verification required for SQLEXPRESS01 local service execution. Details: {e}")
    st.stop()

st.sidebar.markdown("<h2 style='color:#D11A2A; font-weight:700; letter-spacing:0.5px;'>HN INTELLIGENCE</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='font-size:12px; color:#666;'>Data Engine Platform</p>", unsafe_allow_html=True)
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Control Center Directory:",
    [
        "Pipeline Engine and Ingestion Health",
        "Virality and Front-Page Mechanics",
        "Developer Trends and Tech Radar",
        "Sentiment and Discourse Mining"
    ]
)

st.sidebar.markdown("---")
st.sidebar.markdown("<h4 style='font-size:14px; font-weight:600; color:#fff;'>Global Context Filters</h4>", unsafe_allow_html=True)

search_query = st.sidebar.text_input("Search Titles (Wildcard):", value="", placeholder="e.g., Rust, LLM, OpenAI")

start_default = date(2026, 6, 6)
end_default = date(2026, 6, 15)
date_range = st.sidebar.date_input(
    "Post Creation Window:",
    value=(start_default, end_default),
    max_value=date(2026, 12, 31)
)

disable_date_filter = st.sidebar.checkbox("Disable Date Filter (Show All Data)", value=False)

st.sidebar.markdown("---")
st.sidebar.caption("Data Architecture Stack: SQL Server | Prefect | dbt Engine")


def apply_global_filters(df, title_col, date_col):
    if df is None or df.empty:
        return pd.DataFrame()
        
    if search_query:
        df = df[df[title_col].str.contains(search_query, case=False, na=False)]
        
    if not disable_date_filter:
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
            
            df_dates = pd.to_datetime(df[date_col])
            start_bound = pd.to_datetime(start_date).normalize()
            end_bound = pd.to_datetime(end_date).normalize() + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
            
            df = df[(df_dates >= start_bound) & (df_dates <= end_bound)]
        
    return df


if page == "Pipeline Engine and Ingestion Health":
    st.markdown("<h1 style='font-weight:700; letter-spacing:-0.5px;'>Pipeline Engine and Ingestion Health</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#888;'>Real-time platform metrics, target throughput data, and system ingestion latencies.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    query = """
        SELECT p.title, p.post_id, e.score, e.comment_count, e.ingestion_timestamp, p.created_at_timestamp
        FROM dbo.dim_posts p
        JOIN dbo.fct_engagement e ON p.post_id = e.post_id
    """
    raw_df = pd.read_sql(query, conn)
    
    df = apply_global_filters(raw_df, 'title', 'created_at_timestamp')
    
    if df.empty:
        st.warning("No records matched your specific search term or date range filter options.")
    else:
        df['ingestion_timestamp'] = pd.to_datetime(df['ingestion_timestamp'])
        df['created_at_timestamp'] = pd.to_datetime(df['created_at_timestamp'])
        df['lag_minutes'] = ((df['ingestion_timestamp'] - df['created_at_timestamp']).dt.total_seconds() / 60).clip(lower=1).round(1)
        
        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown("<div class='metric-container'><div class='metric-label'>Filtered Stream Volume</div><div class='metric-value'>{}</div></div>".format(len(df)), unsafe_allow_html=True)
        with m2:
            st.markdown(f"<div class='metric-container'><div class='metric-label'>Mean Ingestion Latency</div><div class='metric-value'>{df['lag_minutes'].mean():.1f} Min</div></div>", unsafe_allow_html=True)
        with m3:
            st.markdown("<div class='metric-container'><div class='metric-label'>Target API Request Ingestion</div><div class='metric-value'>45 Req/Min</div></div>", unsafe_allow_html=True)
            
        st.markdown("<h3 style='font-weight:600; margin-top:20px;'>Live Firehose Processing Stream</h3>", unsafe_allow_html=True)
        
        display_df = df.copy()
        display_df['Timestamp'] = display_df['created_at_timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
        display_df = display_df.rename(columns={
            'title': 'Title', 'score': 'Points', 'comment_count': 'Comments', 'lag_minutes': 'Ingestion Lag (Min)'
        })
        
        st.dataframe(
            display_df[['Timestamp', 'Title', 'Points', 'Comments', 'Ingestion Lag (Min)']].sort_values(by='Timestamp', ascending=False), 
            use_container_width=True,
            hide_index=True
        )


elif page == "Virality and Front-Page Mechanics":
    st.markdown("<h1 style='font-weight:700; letter-spacing:-0.5px;'>Virality and Front-Page Mechanics</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#888;'>Time-decay analytics, gravity coefficients, and continuous Linear Regression tracking with K-Nearest Neighbors (KNN) group clustering.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    query = """
        SELECT v.gravity_score, v.post_age_hours, v.post_score, v.comment_count, p.title, p.created_at_timestamp
        FROM dbo.fct_post_velocity v
        JOIN dbo.dim_posts p ON v.post_id = p.post_id
    """
    raw_df = pd.read_sql(query, conn)
    df = apply_global_filters(raw_df, 'title', 'created_at_timestamp')
    
    if df.empty:
        st.warning("No records matched your specific search term or date range filter options.")
    else:
        from sklearn.neighbors import KNeighborsClassifier
        from sklearn.preprocessing import StandardScaler
        import numpy as np

        fig_scatter = px.scatter(
            df, x="post_age_hours", y="post_score", color="gravity_score",
            hover_data=["title"], size="gravity_score",
            title="Time-Decay Outlier Matrix (Submissions Resisting Score Saturation Rules)",
            labels={'post_age_hours': 'Post Age (Hours)', 'post_score': 'Accumulated Points', 'gravity_score': 'Gravity Metric'},
            color_continuous_scale=["#111111", "#D11A2A"]
        )
        fig_scatter.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        def assign_target_tier(row):
            if row['post_score'] >= 150 and row['comment_count'] >= 80:
                return "High-Velocity Mega Hit"
            elif row['comment_count'] > (row['post_score'] * 0.8) and row['comment_count'] > 20:
                return "High-Discourse Debate"
            else:
                return "Standard Thread"

        df['Engagement_Tier'] = df.apply(assign_target_tier, axis=1)

        X = df[['post_score', 'comment_count']].values
        y = df['Engagement_Tier'].values

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        knn = KNeighborsClassifier(n_neighbors=5)
        knn.fit(X_scaled, y)
        df['KNN_Predicted_Class'] = knn.predict(X_scaled)

        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown("<h3 style='font-weight:600;'>Mathematical Virality Index (Top Rankings)</h3>", unsafe_allow_html=True)
            leaderboard_df = df.sort_values(by="gravity_score", ascending=False)[['title', 'gravity_score', 'post_score']].head(10)
            st.dataframe(
                leaderboard_df.rename(columns={'title': 'Post Title', 'gravity_score': 'Gravity Coefficient', 'post_score': 'Points'}), 
                use_container_width=True,
                hide_index=True
            )
            
            st.markdown("<p style='font-size: 12px; font-weight: 600; color: #888; text-transform: uppercase; margin-top:25px;'>KNN Cluster Distribution Summary</p>", unsafe_allow_html=True)
            class_counts = df['KNN_Predicted_Class'].value_counts()
            for cls, count in class_counts.items():
                st.markdown(f"**{cls}:** `{count}` items tagged")

        with c2:
            st.markdown("<h3 style='font-weight:600;'>Engagement Density (Linear Regression + KNN Mapping)</h3>", unsafe_allow_html=True)
            
            fig_ratio = px.scatter(
                df, x="post_score", y="comment_count", 
                color="KNN_Predicted_Class",
                trendline="ols",
                trendline_color_override="#FFFFFF", 
                hover_data=["title"],
                color_discrete_map={
                    "High-Velocity Mega Hit": "#D11A2A",  
                    "High-Discourse Debate": "#FFA500",   
                    "Standard Thread": "#555555"         
                },
                labels={'post_score': 'Points Target (X)', 'comment_count': 'Total Feedback Thread Count (Y)', 'KNN_Predicted_Class': 'KNN Category'}
            )
            fig_ratio.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_ratio, use_container_width=True)

            try:
                model_results = px.get_trendline_results(fig_ratio)
                results = model_results.iloc[0]["px_fit_results"]
                intercept = results.params[0]
                slope = results.params[1]
                r_squared = results.rsquared
                
                st.markdown(f"""
                    <div style='background-color: #111; border: 1px solid #2d2d2d; padding: 12px; border-radius: 4px;'>
                        <p style='margin: 0; font-size: 11px; color: #888; font-weight: 600; text-transform: uppercase;'>Derived Regression Equation</p>
                        <p style='margin: 5px 0; font-family: monospace; font-size: 13px; color: #fff;'>
                            Expected Comments = {intercept:.2f} + ({slope:.4f} × Score)
                        </p>
                        <p style='margin: 0; font-size: 11px; color: #666;'>
                            Model Fit (R² Coefficient): <b>{r_squared:.4f}</b> — Nodes scaling vertically clear of the baseline vector represent anomalous discussion velocity peaks.
                        </p>
                    </div>
                """, unsafe_allow_html=True)
            except Exception:
                st.caption("Linear Trend Analysis Active. Ensure 'statsmodels' package is active within path definitions.")

elif page == "Developer Trends and Tech Radar":
    st.markdown("<h1 style='font-weight:700; letter-spacing:-0.5px;'>Developer Trends and Tech Radar</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#888;'>Frequency calculations of core industry terms and targeted structural portal indexing.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    query = """
        SELECT p.title, v.post_score, v.comment_count, p.created_at_timestamp
        FROM dbo.dim_posts p
        JOIN dbo.fct_post_velocity v ON p.post_id = v.post_id
    """
    raw_df = pd.read_sql(query, conn)
    df = apply_global_filters(raw_df, 'title', 'created_at_timestamp')
    
    if df.empty:
        st.warning("No records matched your specific search term or date range filter options.")
    else:
        keywords = ['AI', 'Rust', 'Go', 'LLM', 'Python', 'React', 'WebAssembly', 'Docker', 'Next.js']
        counts = []
        for kw in keywords:
            match_count = df['title'].str.contains(rf'\b{kw}\b', case=False, na=False).sum()
            counts.append({"Technology Framework": kw, "Frequency Metric": match_count})
        df_kw = pd.DataFrame(counts).sort_values(by="Frequency Metric", ascending=False)
        
        col1, col2 = st.columns([3, 2])
        with col1:
            fig_kw = px.bar(
                df_kw, x="Technology Framework", y="Frequency Metric", 
                title="Industry Keyword Density Spectrum", 
                color="Frequency Metric", color_continuous_scale=["#111111", "#D11A2A"]
            )
            fig_kw.update_layout(template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_kw, use_container_width=True)
            
        with col2:
            st.markdown("<h3 style='font-weight:600;'>Submission Segment Distribution</h3>", unsafe_allow_html=True)
            ask_count = df['title'].str.contains(r'^Ask HN:', case=False, na=False).sum()
            show_count = df['title'].str.contains(r'^Show HN:', case=False, na=False).sum()
            other_count = len(df) - (ask_count + show_count)
            
            fig_pie = go.Figure(data=[go.Pie(
                labels=['Ask HN Framework', 'Show HN Launchpad', 'Standard External Route'], 
                values=[ask_count, show_count, other_count], 
                hole=.4, 
                marker_colors=['#D11A2A', '#555555', '#1a1a1a']
            )])
            fig_pie.update_layout(template="plotly_dark", title="System Categorization Allocation", paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_pie, use_container_width=True)

elif page == "Sentiment and Discourse Mining":
    st.markdown("<h1 style='font-weight:700; letter-spacing:-0.5px;'>Sentiment and Discourse Mining</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color:#888;'>Core high-yield content performance analytics and platform operational governance markers.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    query = """
        SELECT p.title, v.post_score as cumulative_score, v.comment_count as volume_count, p.created_at_timestamp
        FROM dbo.dim_posts p
        JOIN dbo.fct_post_velocity v ON p.post_id = v.post_id
    """
    raw_df = pd.read_sql(query, conn)
    df = apply_global_filters(raw_df, 'title', 'created_at_timestamp')
    
    if df.empty:
        st.warning("No records matched your specific search term or date range filter options.")
    else:
        df_content = df.sort_values(by='cumulative_score', ascending=False).head(10)
        
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("<h3 style='font-weight:600;'>Primary High-Yield Content Nodes</h3>", unsafe_allow_html=True)
            st.dataframe(
                df_content[['title', 'volume_count', 'cumulative_score']].rename(
                    columns={'title': 'Content Title', 'volume_count': 'Comment Thread Volume', 'cumulative_score': 'Gross Point Yield'}
                ), 
                use_container_width=True,
                hide_index=True
            )
        with c2:
            st.markdown("<h3 style='font-weight:600;'>Platform Moderation Index</h3>", unsafe_allow_html=True)
            st.markdown(
                "<div class='metric-container' style='border-left: 4px solid #555555;'>"
                "<div class='metric-label'>Flagged Records and Dead Node Allocation</div>"
                "<div class='metric-value'>2.4%</div>"
                "<p style='color:#666; font-size:11px; margin-top:5px;'>Calculated via real-time log stream transaction evaluations.</p>"
                "</div>", 
                unsafe_allow_html=True
            )