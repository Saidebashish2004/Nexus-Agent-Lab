import streamlit as st
import time
import pandas as pd
import random
from test_gvs import GridState, InverterAction, InverterMode, guardrail_proxy
from simulation_engine import GridSimulator

# --- ENTERPRISE-LEVEL UI CONFIG ---
st.set_page_config(
    page_title="GVS Sentinel | Enterprise Grid",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Enterprise-Grade CSS
st.markdown("""
    <style>
    /* Main Background */
    .stApp { background-color: #0b0e14; color: #e6edf3; }
    
    /* Metrics Styling */
    [data-testid="stMetric"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 8px;
        padding: 20px !important;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Reasoning Box Glassmorphism */
    .reasoning-box {
        background: rgba(22, 27, 34, 0.7);
        border: 1px solid #30363d;
        padding: 25px;
        border-radius: 12px;
        backdrop-filter: blur(10px);
    }
    
    /* Typography Fixes */
    h1, h2, h3 { color: #58a6ff !important; font-family: 'Inter', sans-serif; }
    .stCaption { color: #8b949e !important; }
    
    /* Buttons */
    .stButton>button {
        border-radius: 6px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    </style>
    """, unsafe_allow_html=True)

# --- SESSION STATE ---
if "sim" not in st.session_state:
    st.session_state.sim = GridSimulator()
if "soc" not in st.session_state:
    st.session_state.soc = 0.45 
if "history" not in st.session_state:
    st.session_state.history = []
if "running" not in st.session_state:
    st.session_state.running = False
if "forecast" not in st.session_state:
    st.session_state.forecast = "Clear Skies"

# --- SIDEBAR MISSION CONTROL ---
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/shield-with-crown.png", width=80)
    st.title("GVS SENTINEL")
    st.caption("v3.2 | Enterprise Edge Edition")
    st.divider()
    
    status_color = "🟢 ACTIVE" if st.session_state.running else "🔴 STANDBY"
    st.subheader(f"System: {status_color}")
    
    if not st.session_state.running:
        if st.button("🚀 DEPLOY MISSION", use_container_width=True):
            st.session_state.running = True
            st.rerun()
    else:
        if st.button("🛑 EMERGENCY HALT", use_container_width=True):
            st.session_state.running = False
            st.rerun()
    
    st.divider()
    st.subheader("Global Control")
    speed = st.select_slider("Inference Frequency", options=[5, 2, 1, 0.5], value=2)
    battery_cap = st.number_input("Grid Asset Size (kWh)", value=100)

# --- TOP HUD (Heads-Up Display) ---
header_col1, header_col2 = st.columns([3, 1])
with header_col1:
    st.title("Autonomous Grid Operations Center")
    st.write("Real-time Decentralized Energy Management | **Asset-ID: NEXUS-SENTINEL-01**")

# --- SIMULATION LOOP ---
if st.session_state.running:
    sim = st.session_state.sim
    solar = sim.get_solar_production()
    price = sim.get_market_price()
    load = sim.get_household_load()
    current_time = f"{int(sim.hour):02d}:{int((sim.hour % 1) * 60):02d}"

    # Forecast Logic
    if random.random() < 0.05:
        st.session_state.forecast = random.choice(["Cloudy (Low Yield)", "Storm Alert", "Clear Skies"])

    # HUD METRICS
    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("TIMESTAMP", current_time)
    m2.metric("CURRENT SoC", f"{int(st.session_state.soc * 100)}%", delta=f"{round(st.session_state.soc * battery_cap, 1)} kWh")
    m3.metric("SPOT PRICE ($)", f"{price}", delta="VOLATILE" if price > 0.6 else "STABLE")
    m4.metric("ENVIRONMENT", st.session_state.forecast)

    # REASONING ENGINE
    proposed_mode = InverterMode.IDLE
    reasoning = "Monitoring signals. System balanced."

    if "Storm" in st.session_state.forecast and st.session_state.soc < 0.85:
        proposed_mode = InverterMode.CHARGE
        reasoning = "PREDICTIVE: Storm protocol active. Charging for resilience."
    elif price > 0.70 and st.session_state.soc > 0.20:
        proposed_mode = InverterMode.DISCHARGE
        reasoning = f"STRATEGIC: Price Arbitrage. Executing discharge at ${price}."
    elif solar > load and st.session_state.soc < 0.95:
        proposed_mode = InverterMode.CHARGE
        reasoning = "OPTIMIZATION: Storing solar surplus for peak mitigation."

    # GUARDRAIL INTERFACE
    llm_proposal = InverterAction(mode=proposed_mode, target_kw=5.0, reasoning_trace=reasoning)
    current_phys_state = GridState(
        current_soc=st.session_state.soc,
        current_load_kw=load,
        solar_production_kw=solar,
        grid_active=True,
        last_commanded_soc=st.session_state.soc
    )
    final_action = guardrail_proxy(llm_proposal, current_phys_state)

    # UPDATE STATE
    if final_action.mode == InverterMode.CHARGE:
        st.session_state.soc = min(0.95, st.session_state.soc + 0.05)
    elif final_action.mode == InverterMode.DISCHARGE:
        st.session_state.soc = max(0.10, st.session_state.soc - 0.05)

    st.session_state.history.append({"Time": current_time, "SoC": st.session_state.soc * 100, "Price": price})

    # DASHBOARD BODY
    body_left, body_right = st.columns([2, 1])
    
    with body_left:
        st.subheader("📊 Asset Telemetry")
        if st.session_state.history:
            df = pd.DataFrame(st.session_state.history[-25:])
            st.area_chart(df.set_index("Time")[["SoC"]])

    with body_right:
        st.subheader("🧠 Neural Reasoning")
        st.markdown(f"""
        <div class="reasoning-box">
            <p style="color: #8b949e; font-size: 0.8rem; margin-bottom: 5px;">PROPOSED ACTION</p>
            <h2 style="margin-top: 0px;">{final_action.mode.value}</h2>
            <p style="color: #c9d1d9;">{reasoning}</p>
            <hr style="border-color: #30363d;">
            <p style="color: #8b949e; font-size: 0.7rem;">VALIDATION HASH: {hash(reasoning)}</p>
        </div>
        """, unsafe_allow_html=True)
        
        if "OVERRIDE" in final_action.reasoning_trace:
            st.error(f"⚠️ {final_action.reasoning_trace}")
        else:
            st.caption("🛡️ Verified by Nexus-Guardian Layer")

    sim.step()
    time.sleep(speed)
    st.rerun()

else:
    st.markdown("---")
    st.warning("📡 SYSTEM STANDBY | Awaiting deployment signal from Mission Control.")
    if st.session_state.history:
        st.dataframe(pd.DataFrame(st.session_state.history), use_container_width=True)