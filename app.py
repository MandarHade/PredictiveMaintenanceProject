import os
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
import plotly.express as px
import time

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="GenMaint AI Pro", layout="wide")

# =========================
# PREMIUM CSS
# =========================
st.markdown("""
<style>

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a, #1e293b);
    color: white;
}

/* Cards */
.metric-card {
    padding: 20px;
    border-radius: 15px;
    color: white;
    text-align: center;
    font-weight: bold;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.3);
    transition: 0.3s;
}
.metric-card:hover {
    transform: scale(1.05);
}

.card-blue {
    background: linear-gradient(135deg, #1f77b4, #00c6ff);
}
.card-purple {
    background: linear-gradient(135deg, #6a11cb, #2575fc);
}
.card-green {
    background: linear-gradient(135deg, #11998e, #38ef7d);
}

/* Table styling */
[data-testid="stDataFrame"] {
    background-color: #0f172a;
}
thead tr th {
    background-color: #1e293b !important;
    color: white !important;
}
tbody tr:hover {
    background-color: #334155 !important;
}

/* Buttons */
.stButton>button {
    background: linear-gradient(135deg, #2563eb, #3b82f6);
    color: white;
    border-radius: 10px;
}

/* Input */
.stTextInput>div>div>input {
    background-color: #1e293b;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# =========================
# TITLE
# =========================
st.title("🛠️ GenMaint AI Pro")
st.subheader("🚀 Smart Predictive Maintenance Platform")

# =========================
# SAMPLE DATA
# =========================
def get_data():
    return pd.DataFrame({
        "machine_id":["M101","M102","M103","M104"],
        "machine_type":["Motor","Motor","Pump","Compressor"],
        "date":["2026-03-15","2026-03-16","2026-03-17","2026-03-18"],
        "temperature":[72,92,65,84],
        "vibration":[32,78,20,61],
        "pressure":[45,30,50,33],
        "runtime_hours":[120,260,90,210],
        "downtime_hours":[2,8,1,5],
        "issue_log":[
            "normal inspection",
            "overheating motor noise bearing wear",
            "normal condition",
            "pressure drop vibration spike"
        ]
    })

# =========================
# RISK
# =========================
def risk(row):
    score = 0
    m = row["machine_type"].lower()

    if row["temperature"] > 90: score += 30
    if row["vibration"] > 70: score += 30
    if row["pressure"] < 35: score += 20

    if m == "motor" and row["temperature"] > 85: score += 15
    if m == "pump" and row["pressure"] < 35: score += 15
    if m == "compressor" and row["vibration"] > 60: score += 15

    if "bearing" in row["issue_log"].lower(): score += 20

    if score >= 70: return score,"High"
    elif score >= 40: return score,"Medium"
    return score,"Low"

# =========================
# TREND
# =========================
def trend(df, machine):
    mdf = df[df["machine_id"] == machine].sort_values("date")
    if len(mdf) < 2:
        return "Stable"
    if mdf["temperature"].iloc[-1] > mdf["temperature"].iloc[0]:
        return "🔥 Rising Temp"
    return "Stable"

# =========================
# ROOT CAUSE
# =========================
def root_cause(row):
    causes = []
    if row["temperature"] > 85: causes.append("Overheating")
    if row["vibration"] > 60: causes.append("Bearing issue")
    if row["pressure"] < 35: causes.append("Pressure drop")
    if not causes: return "Normal"
    return ", ".join(causes)

# =========================
# LOAD DATA
# =========================
if "df" not in st.session_state:
    st.session_state.df = get_data()

df = st.session_state.df

# =========================
# SIDEBAR MENU
# =========================
menu = st.sidebar.radio(
    "📂 Navigation",
    ["🏠 Home","📤 Upload","📊 Dashboard","🔍 Prediction","🤖 Chat","📄 Report"]
)

# =========================
# HOME
# =========================
if menu == "🏠 Home":

    # Animated loading
    with st.spinner("Loading Dashboard..."):
        time.sleep(1)

    c1,c2,c3 = st.columns(3)

    c1.markdown(f"<div class='metric-card card-blue'>🔧 Machines<br><h2>{len(df)}</h2></div>",unsafe_allow_html=True)
    c2.markdown(f"<div class='metric-card card-purple'>🌡 Avg Temp<br><h2>{int(df.temperature.mean())}</h2></div>",unsafe_allow_html=True)
    c3.markdown(f"<div class='metric-card card-green'>📈 Avg Vib<br><h2>{int(df.vibration.mean())}</h2></div>",unsafe_allow_html=True)

    st.dataframe(df)

# =========================
# UPLOAD
# =========================
elif menu == "📤 Upload":
    file = st.file_uploader("Upload CSV")
    if file:
        df = pd.read_csv(file)
        st.session_state.df = df
        st.success("Uploaded Successfully")

# =========================
# DASHBOARD
# =========================
elif menu == "📊 Dashboard":
    st.subheader("📊 Analytics")

    fig1 = px.line(df, y="temperature", title="Temperature Trend")
    fig2 = px.line(df, y="vibration", title="Vibration Trend")

    st.plotly_chart(fig1)
    st.plotly_chart(fig2)

# =========================
# PREDICTION
# =========================
elif menu == "🔍 Prediction":
    res = []

    for _,r in df.iterrows():
        s,l = risk(r)
        res.append({
            "Machine":r["machine_id"],
            "Type":r["machine_type"],
            "Risk":s,
            "Level":l,
            "Trend":trend(df,r["machine_id"]),
            "Root Cause":root_cause(r)
        })

    res = pd.DataFrame(res)
    st.dataframe(res)

    st.subheader("🚨 Alerts")
    for _,r in res.iterrows():
        if r["Level"]=="High":
            st.error(f"🔴 {r['Machine']} Critical")
        elif r["Level"]=="Medium":
            st.warning(f"🟡 {r['Machine']} Warning")
        else:
            st.success(f"🟢 {r['Machine']} Safe")

# =========================
# CHAT
# =========================
elif menu == "🤖 Chat":
    q = st.text_input("Ask about machines")

    if q:
        if "highest" in q:
            st.write("M102 is highest risk")
        else:
            st.write("Try asking about risk")

# =========================
# REPORT
# =========================
elif menu == "📄 Report":
    st.download_button("Download CSV", df.to_csv(index=False), "report.csv")