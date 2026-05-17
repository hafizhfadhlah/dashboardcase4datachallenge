import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

# Konfigurasi Halaman
st.set_page_config(page_title="Dashboard Bank Bogor Raya", page_icon="🏦", layout="wide")

# 1. Load Data
@st.cache_data
def load_data():
    # Pastikan nama file sesuai dengan yang ada di folder kamu
    df = pd.read_excel("Data Banking Case 4 Data Challenge.xlsx")
    df['Datetime'] = pd.to_datetime(df['Datetime'])
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("File dataset 'bank_data.csv' tidak ditemukan. Pastikan file ada di direktori yang sama.")
    st.stop()

# Daftar 10 Touchpoints berdasarkan kolom dataset
touchpoints = [
    'Account Opening', 'ATM Service', 'Mobile Banking', 'Internet Banking', 
    'Customer Service', 'Loan Application', 'Complaint Handling', 
    'Branch Cleanliness', 'Staff Friendliness', 'Transaction Speed'
]

# 2. Sidebar - Filters
st.sidebar.title("🏦 Filter Dashboard")

# Filter Time Series
min_date = df['Datetime'].min().date()
max_date = df['Datetime'].max().date()
date_selection = st.sidebar.date_input("Rentang Waktu (Time Series)", [min_date, max_date])

# Handling date_input if user only selects one date
if len(date_selection) == 2:
    start_date, end_date = date_selection
else:
    start_date = end_date = date_selection[0]

# Filter Branch
branches = df['Branch'].unique()
selected_branches = st.sidebar.multiselect("Pilih Cabang (Branch/Area)", branches, default=branches)

# Filter Touchpoint
selected_touchpoint = st.sidebar.selectbox("Pilih Touchpoint untuk dianalisis", touchpoints)

# Terapkan Filter pada Dataframe
mask = (df['Datetime'].dt.date >= start_date) & \
       (df['Datetime'].dt.date <= end_date) & \
       (df['Branch'].isin(selected_branches))
filtered_df = df[mask]

# Jika data kosong setelah difilter
if filtered_df.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini.")
    st.stop()

# 3. Main Page & KPI Metrics
st.title("📊 Dashboard Kinerja Bank Bogor Raya")
st.markdown("Analisis performa layanan, kepuasan pelanggan, dan touchpoint cabang.")

# Perhitungan KPI
# Asumsi NPS skala 0-10 (Promoter: 9-10, Passive: 7-8, Detractor: 0-6)
total_responses = len(filtered_df)
promoters = len(filtered_df[filtered_df['NPS'] >= 9])
detractors = len(filtered_df[filtered_df['NPS'] <= 6])
nps_score = ((promoters - detractors) / total_responses * 100) if total_responses > 0 else 0

csi_mean = filtered_df['CSI'].mean()
loyalty_mean = filtered_df['Loyalty'].mean()
ces_mean = filtered_df['CES'].mean()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Net Promoter Score (NPS)", f"{nps_score:.1f}")
col2.metric("Customer Satisfaction (CSI)", f"{csi_mean:.2f} / 5.0")
col3.metric("Customer Loyalty Index", f"{loyalty_mean:.2f} / 5.0")
col4.metric("Customer Effort Score (CES)", f"{ces_mean:.2f} / 5.0")

st.divider()

# 4. Visualisasi Data (Charts)
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    st.subheader(f"📈 Tren Waktu: {selected_touchpoint}")
    # Group by tanggal untuk melihat tren harian
    daily_trend = filtered_df.groupby(filtered_df['Datetime'].dt.date)[selected_touchpoint].mean().reset_index()
    fig_trend = px.line(daily_trend, x='Datetime', y=selected_touchpoint, 
                        markers=True, title=f"Rata-rata Skor {selected_touchpoint} per Hari")
    st.plotly_chart(fig_trend, use_container_width=True)

with col_chart2:
    st.subheader("🏢 CSI Berdasarkan Cabang")
    # Group by cabang untuk membandingkan CSI
    branch_csi = filtered_df.groupby('Branch')['CSI'].mean().reset_index().sort_values(by='CSI', ascending=False)
    fig_bar = px.bar(branch_csi, x='CSI', y='Branch', orientation='h', 
                     color='CSI', color_continuous_scale='Blues',
                     title="Rata-rata CSI tiap Cabang")
    st.plotly_chart(fig_bar, use_container_width=True)

st.divider()

# 5. Insight & Recommendation (Dinamis)
st.subheader("💡 Insight & Recommendation")

# Mencari cabang terbaik dan terburuk berdasarkan CSI (dari data yang difilter)
best_branch = branch_csi.iloc[0]['Branch']
best_csi = branch_csi.iloc[0]['CSI']
worst_branch = branch_csi.iloc[-1]['Branch']
worst_csi = branch_csi.iloc[-1]['CSI']

# Mencari rata-rata touchpoint yang dipilih
avg_touchpoint = filtered_df[selected_touchpoint].mean()

st.info(f"""
**Business Insights:**
* **NPS Keseluruhan:** Dari periode dan cabang yang dipilih, nilai NPS berada di angka **{nps_score:.1f}**. Jika angka negatif atau di bawah 30, perbankan memiliki lebih banyak detractor (pelanggan yang tidak puas) dibandingkan promoter.
* **Performa Cabang:** Cabang dengan tingkat kepuasan (CSI) tertinggi adalah **{best_branch}** ({best_csi:.2f}), sedangkan yang paling membutuhkan perhatian adalah **{worst_branch}** ({worst_csi:.2f}).
* **Fokus Touchpoint ({selected_touchpoint}):** Rata-rata skor pelanggan untuk layanan ini adalah **{avg_touchpoint:.2f}**. 

**Recommendation:**
* Lakukan *knowledge sharing* dari cabang **{best_branch}** ke cabang **{worst_branch}** terkait SOP pelayanan.
* Jika metrik **{selected_touchpoint}** berada di bawah target perusahaan, segera evaluasi proses bisnis di area tersebut (misal: jika Transaction Speed rendah, pertimbangkan penambahan staf di jam sibuk atau pembaruan sistem aplikasi).
* Pertahankan dan tingkatkan program loyalitas untuk mendorong skor NPS menjadi lebih positif.
""")