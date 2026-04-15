import streamlit as st
import pandas as pd
import time
import datetime
from data_buffer import DataBuffer
from serial_reader import SerialBPMReader
from risk_engine import RiskEngine
from alert_system import AlertSystem

# Page configuration
st.set_page_config(
    page_title="Cardiac BPM Monitor",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'data_buffer' not in st.session_state:
    st.session_state.data_buffer = DataBuffer()
    st.session_state.serial_reader = SerialBPMReader()
    st.session_state.risk_engine = RiskEngine()
    st.session_state.alert_system = AlertSystem(cooldown_seconds=30)
    st.session_state.bpm_history = pd.DataFrame(columns=['time', 'bpm'])
    st.session_state.risk_history = pd.DataFrame(columns=['time', 'risk_score'])
    st.session_state.reading_count = 0
    st.session_state.running = False

# Title
st.markdown("# ❤️ Cardiac BPM Monitoring System")
st.markdown("---")

# Patient Profiles Database
patient_profiles = {
    'patient_001': {
        'name': 'Ahmed Hassan',
        'age': 65,
        'condition': 'Cardiac Risk',
        'scenario': 'stable'
    },
    'patient_002': {
        'name': 'Sarah Johnson',
        'age': 58,
        'condition': 'High BP Monitor',
        'scenario': 'gradual_rise'
    },
    'patient_003': {
        'name': 'John Smith',
        'age': 72,
        'condition': 'Arrhythmia Watch',
        'scenario': 'sudden_spike'
    }
}

# Sidebar controls
with st.sidebar:
    st.header("👤 Patient Profile")
    
    patient_id = st.selectbox(
        "Select Patient",
        list(patient_profiles.keys()),
        key="patient_id"
    )
    
    # Display patient profile
    profile = patient_profiles[patient_id]
    st.info(f"""
    **{profile['name']}**  
    Age: {profile['age']} years  
    Condition: {profile['condition']}
    """)
    
    st.divider()
    st.header("⚙️ Monitoring")
    
    scenario = st.selectbox(
        "Simulator Scenario",
        ["stable", "gradual_rise", "sudden_spike"],
        key="scenario"
    )
    
    # Set scenario if using simulator
    if st.session_state.serial_reader.using_simulator:
        st.session_state.serial_reader.use_scenario(scenario)
    
    st.subheader("Connection Status")
    if st.session_state.serial_reader.using_simulator:
        st.warning("📊 Simulator Mode (No Arduino detected)")
    else:
        st.success("📱 Arduino Connected")
    
    st.divider()
    st.subheader("Session Stats")
    st.metric("Readings Processed", st.session_state.reading_count)
    
    refresh_interval = st.slider(
        "Refresh Interval (ms)",
        min_value=500,
        max_value=3000,
        value=1000,
        step=500,
        key="refresh_interval"
    )

# 3-Column Header Layout
col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("📊 Live BPM")
    bpm_placeholder = st.empty()

with col2:
    st.subheader("📈 Risk Score")
    risk_placeholder = st.empty()

with col3:
    st.subheader("🚨 Severity Badge")
    severity_placeholder = st.empty()

st.divider()

# Multi-Patient Panel
st.subheader("👥 Multi-Patient Overview")
mp_col1, mp_col2, mp_col3 = st.columns(3)

with mp_col1:
    patient_a_key = 'patient_001'
    st.markdown(f"### {patient_profiles[patient_a_key]['name']}")
    mp_a_placeholder = st.empty()

with mp_col2:
    patient_b_key = 'patient_002'
    st.markdown(f"### {patient_profiles[patient_b_key]['name']}")
    mp_b_placeholder = st.empty()

with mp_col3:
    patient_c_key = 'patient_003'
    st.markdown(f"### {patient_profiles[patient_c_key]['name']}")
    mp_c_placeholder = st.empty()

st.divider()

# Line Chart Section
st.subheader("📉 BPM Trend (Last 30 Readings)")
chart_placeholder = st.empty()

# Auto-update section
auto_refresh = st.checkbox("🔄 Auto Refresh", value=False)
monitor_button = st.button("Start Monitoring", key="monitor_btn")

placeholder_status = st.empty()

# Main monitoring loop
if monitor_button or auto_refresh:
    st.session_state.running = True
    
    if monitor_button:
        # Single read when button clicked
        reading = st.session_state.serial_reader.read_bpm()
        if reading:
            timestamp, bpm = reading
            st.session_state.data_buffer.add_reading(patient_id, bpm)
            readings = st.session_state.data_buffer.get_readings(patient_id)
            
            if len(readings) >= 2:
                risk_report = st.session_state.risk_engine.generate_risk_report(patient_id, readings)
                
                # Store history
                new_row_bpm = pd.DataFrame({
                    'time': [datetime.datetime.now()],
                    'bpm': [bpm]
                })
                st.session_state.bpm_history = pd.concat(
                    [st.session_state.bpm_history, new_row_bpm],
                    ignore_index=True
                )
                
                new_row_risk = pd.DataFrame({
                    'time': [datetime.datetime.now()],
                    'risk_score': [risk_report['risk_score']]
                })
                st.session_state.risk_history = pd.concat(
                    [st.session_state.risk_history, new_row_risk],
                    ignore_index=True
                )
                
                st.session_state.reading_count += 1
                
                # Update metrics
                with col1:
                    bpm_placeholder.metric(
                        "Current BPM",
                        f"{bpm}",
                        delta=f"{risk_report['trend_direction']}"
                    )
                
                with col2:
                    risk_placeholder.metric(
                        "Risk Score",
                        f"{risk_report['risk_score']:.2f}",
                        delta=risk_report['risk_level']
                    )
                
                with col3:
                    # Color-coded severity
                    if risk_report['risk_level'] == 'CRITICAL':
                        severity_placeholder.markdown("""
                        <div style='background-color: #ff4444; padding: 20px; border-radius: 10px; text-align: center;'>
                            <h3 style='color: white; margin: 0;'>🚨 CRITICAL 🚨</h3>
                        </div>
                        """, unsafe_allow_html=True)
                    elif risk_report['risk_level'] == 'HIGH':
                        severity_placeholder.markdown("""
                        <div style='background-color: #ffaa00; padding: 20px; border-radius: 10px; text-align: center;'>
                            <h3 style='color: white; margin: 0;'>⚠️ HIGH ⚠️</h3>
                        </div>
                        """, unsafe_allow_html=True)
                    elif risk_report['risk_level'] == 'MODERATE':
                        severity_placeholder.markdown("""
                        <div style='background-color: #ffdd00; padding: 20px; border-radius: 10px; text-align: center;'>
                            <h3 style='color: #333; margin: 0;'>⚡ MODERATE ⚡</h3>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        severity_placeholder.markdown("""
                        <div style='background-color: #44cc44; padding: 20px; border-radius: 10px; text-align: center;'>
                            <h3 style='color: white; margin: 0;'>✅ LOW ✅</h3>
                        </div>
                        """, unsafe_allow_html=True)
                
                # Update line chart with rolling window (last 30 readings)
                if len(st.session_state.bpm_history) > 0:
                    chart_data = st.session_state.bpm_history.tail(30).copy()
                    chart_data['time'] = pd.to_datetime(chart_data['time'])
                    chart_data = chart_data.set_index('time')
                    chart_placeholder.line_chart(chart_data['bpm'], use_container_width=True)
                
                # Check for alerts
                alert_fired = st.session_state.alert_system.fire_alert(patient_id, risk_report)
                if alert_fired:
                    st.balloons()
                    placeholder_status.warning(f"🚨 CRITICAL ALERT fired for {patient_id}!")
                
                # Update multi-patient cards
                risk_badge = "✅ LOW" if risk_report['risk_level'] == 'LOW' else \
                             "⚡ MODERATE" if risk_report['risk_level'] == 'MODERATE' else \
                             "⚠️ HIGH" if risk_report['risk_level'] == 'HIGH' else \
                             "🚨 CRITICAL"
                
                # Color coding for multi-patient panel
                if risk_report['risk_level'] == 'CRITICAL':
                    badge_color = "#ff4444"
                    text_color = "white"
                elif risk_report['risk_level'] == 'HIGH':
                    badge_color = "#ffaa00"
                    text_color = "white"
                elif risk_report['risk_level'] == 'MODERATE':
                    badge_color = "#ffdd00"
                    text_color = "#333"
                else:  # LOW
                    badge_color = "#44cc44"
                    text_color = "white"
                
                card_html = f"""
                <div style='background-color: {badge_color}; padding: 15px; border-radius: 8px;'>
                    <p style='color: {text_color}; margin: 5px 0;'><strong>BPM:</strong> {bpm} bpm</p>
                    <p style='color: {text_color}; margin: 5px 0;'><strong>Risk:</strong> {risk_report['risk_score']:.2f}</p>
                    <p style='color: {text_color}; margin: 5px 0;'><strong>Status:</strong> {risk_badge}</p>
                </div>
                """
                
                if patient_id == patient_a_key:
                    with mp_col1:
                        mp_a_placeholder.markdown(card_html, unsafe_allow_html=True)
                elif patient_id == patient_b_key:
                    with mp_col2:
                        mp_b_placeholder.markdown(card_html, unsafe_allow_html=True)
                elif patient_id == patient_c_key:
                    with mp_col3:
                        mp_c_placeholder.markdown(card_html, unsafe_allow_html=True)
    
    
    if auto_refresh:
        # Continuous monitoring mode
        placeholder_status.info("🔄 Auto-refreshing... Press Ctrl+C to stop")
        
        for _ in range(60):  # Run for 60 iterations
            reading = st.session_state.serial_reader.read_bpm()
            if reading:
                timestamp, bpm = reading
                st.session_state.data_buffer.add_reading(patient_id, bpm)
                readings = st.session_state.data_buffer.get_readings(patient_id)
                
                if len(readings) >= 2:
                    risk_report = st.session_state.risk_engine.generate_risk_report(patient_id, readings)
                    
                    # Store history
                    new_row_bpm = pd.DataFrame({
                        'time': [datetime.datetime.now()],
                        'bpm': [bpm]
                    })
                    st.session_state.bpm_history = pd.concat(
                        [st.session_state.bpm_history, new_row_bpm],
                        ignore_index=True
                    )
                    
                    st.session_state.reading_count += 1
                    
                    # Update metrics
                    with col1:
                        bpm_placeholder.metric(
                            "Current BPM",
                            f"{bpm}",
                            delta=f"{risk_report['trend_direction']}"
                        )
                    
                    with col2:
                        risk_placeholder.metric(
                            "Risk Score",
                            f"{risk_report['risk_score']:.2f}",
                            delta=risk_report['risk_level']
                        )
                    
                    with col3:
                        if risk_report['risk_level'] == 'CRITICAL':
                            severity_placeholder.markdown("""
                            <div style='background-color: #ff4444; padding: 20px; border-radius: 10px; text-align: center;'>
                                <h3 style='color: white; margin: 0;'>🚨 CRITICAL 🚨</h3>
                            </div>
                            """, unsafe_allow_html=True)
                        elif risk_report['risk_level'] == 'HIGH':
                            severity_placeholder.markdown("""
                            <div style='background-color: #ffaa00; padding: 20px; border-radius: 10px; text-align: center;'>
                                <h3 style='color: white; margin: 0;'>⚠️ HIGH ⚠️</h3>
                            </div>
                            """, unsafe_allow_html=True)
                        elif risk_report['risk_level'] == 'MODERATE':
                            severity_placeholder.markdown("""
                            <div style='background-color: #ffdd00; padding: 20px; border-radius: 10px; text-align: center;'>
                                <h3 style='color: #333; margin: 0;'>⚡ MODERATE ⚡</h3>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            severity_placeholder.markdown("""
                            <div style='background-color: #44cc44; padding: 20px; border-radius: 10px; text-align: center;'>
                                <h3 style='color: white; margin: 0;'>✅ LOW ✅</h3>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    # Update line chart with rolling window
                    if len(st.session_state.bpm_history) > 0:
                        chart_data = st.session_state.bpm_history.tail(30).copy()
                        chart_data['time'] = pd.to_datetime(chart_data['time'])
                        chart_data = chart_data.set_index('time')
                        chart_placeholder.line_chart(chart_data['bpm'], use_container_width=True)
                    
                    # Check for alerts
                    st.session_state.alert_system.fire_alert(patient_id, risk_report)
                    
                    # Update multi-patient cards
                    risk_badge = "✅ LOW" if risk_report['risk_level'] == 'LOW' else \
                                 "⚡ MODERATE" if risk_report['risk_level'] == 'MODERATE' else \
                                 "⚠️ HIGH" if risk_report['risk_level'] == 'HIGH' else \
                                 "🚨 CRITICAL"
                    
                    # Color coding for multi-patient panel
                    if risk_report['risk_level'] == 'CRITICAL':
                        badge_color = "#ff4444"
                        text_color = "white"
                    elif risk_report['risk_level'] == 'HIGH':
                        badge_color = "#ffaa00"
                        text_color = "white"
                    elif risk_report['risk_level'] == 'MODERATE':
                        badge_color = "#ffdd00"
                        text_color = "#333"
                    else:  # LOW
                        badge_color = "#44cc44"
                        text_color = "white"
                    
                    card_html = f"""
                    <div style='background-color: {badge_color}; padding: 15px; border-radius: 8px;'>
                        <p style='color: {text_color}; margin: 5px 0;'><strong>BPM:</strong> {bpm} bpm</p>
                        <p style='color: {text_color}; margin: 5px 0;'><strong>Risk:</strong> {risk_report['risk_score']:.2f}</p>
                        <p style='color: {text_color}; margin: 5px 0;'><strong>Status:</strong> {risk_badge}</p>
                    </div>
                    """
                    
                    if patient_id == patient_a_key:
                        with mp_col1:
                            mp_a_placeholder.markdown(card_html, unsafe_allow_html=True)
                    elif patient_id == patient_b_key:
                        with mp_col2:
                            mp_b_placeholder.markdown(card_html, unsafe_allow_html=True)
                    elif patient_id == patient_c_key:
                        with mp_col3:
                            mp_c_placeholder.markdown(card_html, unsafe_allow_html=True)
                    
                    # Refresh interval
                    time.sleep(st.session_state.refresh_interval / 1000)
                    st.rerun()

# Footer with additional info
st.divider()
col_info1, col_info2, col_info3 = st.columns(3)

with col_info1:
    if len(st.session_state.bpm_history) > 0:
        avg_bpm = st.session_state.bpm_history['bpm'].mean()
        st.metric("Average BPM", f"{avg_bpm:.1f}")

with col_info2:
    if len(st.session_state.bpm_history) > 0:
        min_bpm = st.session_state.bpm_history['bpm'].min()
        max_bpm = st.session_state.bpm_history['bpm'].max()
        st.metric("BPM Range", f"{int(min_bpm)}-{int(max_bpm)}")

with col_info3:
    alert_summary = st.session_state.alert_system.get_all_alerts_summary()
    st.metric("Total Alerts", alert_summary['total_alert_count'])
