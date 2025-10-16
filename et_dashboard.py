# =========================================================
# ET Dashboard - Interactive Streamlit App
# Author: Mushtariybegim Akhmad
# =========================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import requests

# =========================
# CONFIG
# =========================
st.set_page_config(
    page_title="Evapotranspiration Dashboard",
    page_icon="💧",
    layout="wide"
)

# =========================
# LOAD CUSTOM CSS (Google Drive)
# =========================
css_url = "https://drive.google.com/uc?export=download&id=13-9997rbXpkM24vbhIEXXW5BeiOD-dwY"

try:
    response = requests.get(css_url)
    if response.status_code == 200:
        st.markdown(f"<style>{response.text}</style>", unsafe_allow_html=True)
    else:
        st.warning("⚠️ Could not load custom CSS from Google Drive.")
except Exception as e:
    st.warning(f"⚠️ CSS load failed: {e}")

# =========================
# LOAD DATA
# =========================
@st.cache_data
def load_data(file):
    df = pd.read_csv(file)
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['ET_mm_day'])
    return df

# =========================
# FILE UPLOAD
# =========================
st.sidebar.header("📂 Data Source")
uploaded_file = st.sidebar.file_uploader("Upload your ET CSV file", type=["csv"])

if not uploaded_file:
    st.warning("Please upload a CSV file to begin.")
    st.stop()

try:
    df = load_data(uploaded_file)
except Exception as e:
    st.error(f"❌ Failed to load CSV: {e}")
    st.stop()

# =========================
# SIDEBAR FILTERS
# =========================
st.sidebar.header("🔍 Filters")

districts = sorted(df['District'].dropna().unique())
crops = sorted(df['croptype'].dropna().unique())
dates = sorted(df['date'].dropna().unique())

selected_districts = st.sidebar.multiselect("Select District(s):", districts, default=districts)
selected_crops = st.sidebar.multiselect("Select Crop Type(s):", crops, default=crops)
selected_dates = st.sidebar.multiselect("Select Date(s):", dates, default=dates)

filtered_df = df[
    (df['District'].isin(selected_districts)) &
    (df['croptype'].isin(selected_crops)) &
    (df['date'].isin(selected_dates))
]

# =========================
# METRICS SUMMARY
# =========================
st.title("💧 Evapotranspiration Analysis Dashboard")
st.caption("Interactive exploration of ET results by district, crop type, and time period")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Records", len(filtered_df))
col2.metric("Average ET (mm/day)", f"{filtered_df['ET_mm_day'].mean():.2f}")
col3.metric("Max ET", f"{filtered_df['ET_mm_day'].max():.2f}")
col4.metric("Min ET", f"{filtered_df['ET_mm_day'].min():.2f}")

# =========================
# 1️⃣ ET Over Time by Crop Type
# =========================
st.subheader("📈 Average ET Over Time by Crop Type")
avg_et_time = (
    filtered_df.groupby(['date', 'croptype'])['ET_mm_day']
    .mean().reset_index()
)
fig1 = px.line(
    avg_et_time,
    x='date', y='ET_mm_day',
    color='croptype',
    title='ET Trends Over Time by Crop Type',
    markers=True
)
st.plotly_chart(fig1, use_container_width=True)

# =========================
# 2️⃣ ET Distribution Across Districts
# =========================
st.subheader("📊 ET Distribution Across Districts")
fig2 = px.box(
    filtered_df,
    x='District', y='ET_mm_day',
    color='District',
    title='ET Distribution by District'
)
fig2.update_layout(showlegend=False)
st.plotly_chart(fig2, use_container_width=True)

# =========================
# 3️⃣ NDVI vs ET (Simplified)
# =========================
st.subheader("🌿 NDVI vs ET by Crop Type")
sample_df = filtered_df.sample(frac=0.2, random_state=42) if len(filtered_df) > 10000 else filtered_df
fig3 = px.scatter(
    sample_df,
    x='NDVI_mean', y='ET_mm_day',
    color='croptype',
    opacity=0.6,
    trendline='ols',
    title='NDVI vs ET (Sampled Data)'
)
st.plotly_chart(fig3, use_container_width=True)

# =========================
# 4️⃣ LST vs ET
# =========================
st.subheader("🌡️ Land Surface Temperature vs ET by District")
fig4 = px.scatter(
    sample_df,
    x='LST_mean', y='ET_mm_day',
    color='District',
    opacity=0.6,
    trendline='ols',
    title='LST vs ET Across Districts'
)
st.plotly_chart(fig4, use_container_width=True)

# =========================
# 5️⃣ Summary Statistics
# =========================
st.subheader("📋 Summary Statistics by Crop Type & District")
summary = filtered_df.groupby(['District', 'croptype']).agg(
    mean_ET=('ET_mm_day', 'mean'),
    std_ET=('ET_mm_day', 'std'),
    min_ET=('ET_mm_day', 'min'),
    max_ET=('ET_mm_day', 'max'),
    mean_NDVI=('NDVI_mean', 'mean'),
    mean_LST=('LST_mean', 'mean')
).reset_index()
st.dataframe(summary, use_container_width=True)

# =========================
# 6️⃣ Export Option
# =========================
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=filtered_df.to_csv(index=False).encode('utf-8'),
    file_name='filtered_et_data.csv',
    mime='text/csv'
)
