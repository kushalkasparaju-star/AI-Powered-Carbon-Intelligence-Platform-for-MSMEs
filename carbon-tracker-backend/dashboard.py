import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

# --- Configuration ---
st.set_page_config(
    page_title="Carbon Intelligence Platform",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Base URL for the FastAPI Backend
API_BASE_URL = "http://127.0.0.1:8001"

# --- Styling ---
st.markdown("""
<style>
    .reportview-container .main .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-right: 2rem;
        padding-left: 2rem;
        padding-bottom: 2rem;
    }
    .metric-card {
        background-color: #1E1E1E;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        text-align: center;
        border-top: 4px solid #4CAF50;
    }
    .metric-value {
        font-size: 36px;
        font-weight: bold;
        color: #4CAF50;
        margin: 10px 0;
    }
    .metric-label {
        font-size: 14px;
        color: #A0A0A0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    div[data-testid="stMetricValue"] {
        font-size: 2rem;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 50px;
        font-weight: bold;
        background-color: #4CAF50;
        color: white;
        border: none;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #45a049;
        box-shadow: 0 4px 8px rgba(76, 175, 80, 0.3);
    }
    .success-text {
        color: #4CAF50;
        font-weight: bold;
    }
    .warning-text {
        color: #FFC107;
        font-weight: bold;
    }
    .danger-text {
        color: #F44336;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- App Header ---
col_head1, col_head2 = st.columns([1, 5])
with col_head1:
    st.image("https://cdn-icons-png.flaticon.com/512/2874/2874808.png", width=80)
with col_head2:
    st.title("Carbon Intelligence Platform")
    st.markdown("*AI-Powered Emission Tracking & Sustainability Insights*")

st.markdown("---")

# --- Initialize session state ---
if 'calculation_done' not in st.session_state:
    st.session_state.calculation_done = False
if 'results' not in st.session_state:
    st.session_state.results = None

# --- Main Layout ---
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📊 Input Data")
    with st.form("emission_form"):
        st.markdown("**Enter Company Details**")
        company_name = st.text_input("Company Name", value="Acme Corp")
        
        st.markdown("**Monthly Consumption Metrics**")
        electricity = st.number_input("Electricity (kWh)", min_value=0.0, value=500.0, step=10.0)
        diesel = st.number_input("Diesel (Litres)", min_value=0.0, value=40.0, step=5.0)
        petrol = st.number_input("Petrol (Litres)", min_value=0.0, value=10.0, step=2.0)
        transport = st.number_input("Transport Distance (km)", min_value=0.0, value=120.0, step=10.0)
        
        submit_button = st.form_submit_button("Calculate Emissions & AI Insights")

    if submit_button:
        with st.spinner("Analyzing data and generating ML predictions..."):
            try:
                payload = {
                    "company_name": company_name,
                    "electricity": electricity,
                    "diesel": diesel,
                    "petrol": petrol,
                    "transport": transport
                }
                
                # Call backend API
                response = requests.post(f"{API_BASE_URL}/calculate-emission", json=payload)
                
                if response.status_code == 200:
                    st.session_state.results = response.json()
                    st.session_state.calculation_done = True
                    st.session_state.company_name = company_name
                    # Optional artificial delay for better UX effect
                    time.sleep(0.5)
                else:
                    st.error(f"Error connecting to backend: {response.text}")
            except Exception as e:
                st.error(f"Failed to reach API server. Ensure backend is running on port 8001. Details: {e}")

with col2:
    if not st.session_state.calculation_done:
        # Show Demo/Historical Dashboard when no calculation
        st.subheader("📈 Carbon Tracker Overview")
        
        try:
            db_res = requests.get(f"{API_BASE_URL}/dashboard-data")
            if db_res.status_code == 200:
                dashboard_data = db_res.json()
                records = dashboard_data.get("records", [])
                
                if records:
                    st.markdown(f"**Historical Data Overview** ({len(records)} records analyzed)")
                    
                    df = pd.DataFrame(records)
                    
                    # Ensure timestamp exists and is sortable
                    if "timestamp" in df.columns:
                        df["timestamp"] = pd.to_datetime(df["timestamp"])
                        df = df.sort_values(by="timestamp")
                        
                        # Time series line chart
                        fig_trend = px.line(
                            df, x="timestamp", y="total_emission", 
                            color="company_name", markers=True,
                            title="Total Carbon Emissions Trend",
                            labels={"total_emission": "Total CO2 (kg)", "timestamp": "Date", "company_name": "Company"}
                        )
                        fig_trend.update_layout(
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            hovermode="x unified"
                        )
                        st.plotly_chart(fig_trend, use_container_width=True)
                else:
                    st.info("No historical data found. Enter data and calculate to see results.")
                    
        except:
            st.info("Backend server not reachable or no demo data seeded. Start the API Server.")
            
    else:
        # Results View
        res = st.session_state.results
        breakdown = res["emission_breakdown"]
        score = res.get("sustainability_score", 0)
        anomaly = res.get("anomaly_status", "normal")
        predicted = res.get("predicted_emission", 0)
        
        st.subheader(f"Results for {st.session_state.company_name}")
        
        # --- Top Metric Row ---
        m1, m2, m3 = st.columns(3)
        
        with m1:
            st.markdown(f"""
            <div class="metric-card" style="border-top-color: #2196F3;">
                <div class="metric-label">Total Current Emission</div>
                <div class="metric-value">{breakdown['total_emission']:.1f}</div>
                <div class="metric-label">kg CO2</div>
            </div>
            """, unsafe_allow_html=True)
            
        with m2:
            st.markdown(f"""
            <div class="metric-card" style="border-top-color: #9C27B0;">
                <div class="metric-label">ML Predicted Emission</div>
                <div class="metric-value">{predicted:.1f}</div>
                <div class="metric-label">kg CO2</div>
            </div>
            """, unsafe_allow_html=True)
            
        with m3:
            # Color coding score
            score_color = "#4CAF50" if score > 70 else "#FFC107" if score > 40 else "#F44336"
            st.markdown(f"""
            <div class="metric-card" style="border-top-color: {score_color};">
                <div class="metric-label">Sustainability Score</div>
                <div class="metric-value" style="color: {score_color}">{score:.1f} / 100</div>
                <div class="metric-label">Rating</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # --- Charts Row ---
        c1, c2 = st.columns(2)
        
        with c1:
            # Prepare data formatting for Bar chart
            source_labels = ["Electricity", "Diesel", "Petrol", "Transport"]
            source_values = [
                breakdown["electricity_emission"],
                breakdown["diesel_emission"],
                breakdown["petrol_emission"],
                breakdown["transport_emission"]
            ]
            df_breakdown = pd.DataFrame({"Source": source_labels, "Emissions (kg CO2)": source_values})
            
            fig_bar = px.bar(
                df_breakdown, x="Source", y="Emissions (kg CO2)",
                color="Source", title="Emission Breakdown by Source",
                text_auto='.1f'
            )
            fig_bar.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_bar, use_container_width=True)
            
        with c2:
            st.markdown("#### 🤖 AI Analyst Report")
            
            # Anomaly UI
            if anomaly == "anomaly":
                st.markdown("⚠️ <span class='danger-text'>ANOMALY DETECTED:</span> Your consumption pattern is significantly outside normal operating parameters.", unsafe_allow_html=True)
            else:
                st.markdown("✅ <span class='success-text'>NORMAL OPERATIONS:</span> Consumption falls within expected ranges.", unsafe_allow_html=True)
                
            st.markdown("---")
            st.markdown("**Sustainability Recommendations:**")
            
            for rec in res["recommendations"]:
                st.info(f"💡 {rec}")
                
            # Report Gen Button
            st.markdown("<br>", unsafe_allow_html=True)
            dl_url = f"{API_BASE_URL}/download-report?company_name={st.session_state.company_name}"
            st.markdown(f'<a href="{dl_url}" target="_blank"><button style="width:100%; border-radius:8px; height:40px; font-weight:bold; background-color:#2196F3; color:white; border:none; cursor:pointer;">📥 Download Full PDF Report</button></a>', unsafe_allow_html=True)
