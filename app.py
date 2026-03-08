import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import math

# PENGATURAN HALAMAN APLIKASI
st.set_page_config(page_title="Simulasi Tangki Air", layout="wide")

# JUDUL APLIKASI
st.title("💧 Simulasi Distribusi Air pada Tangki")
st.markdown("""
Program ini digunakan untuk mensimulasikan perilaku air dalam sebuah tangki berbentuk silinder.
Pengguna dapat mengatur ukuran tangki serta laju aliran air yang masuk dan keluar,
kemudian sistem akan menghitung waktu pengisian, pengosongan, serta perubahan tinggi air.
""")

st.divider()

# SIDEBAR UNTUK INPUT PARAMETER
st.sidebar.header("⚙️ Parameter Tangki")

# Dimensi tangki
st.sidebar.subheader("Dimensi Tangki")
tank_radius = st.sidebar.number_input("Jari-jari Tangki (meter)", min_value=0.1, value=1.5, step=0.1)
tank_height = st.sidebar.number_input("Tinggi Maksimum Tangki (meter)", min_value=1.0, value=3.0, step=0.5)

# Debit air
st.sidebar.subheader("Debit Air")
inlet_lpm = st.sidebar.number_input("Debit Masuk (Liter/menit)", min_value=0.0, value=100.0, step=10.0)
outlet_lpm = st.sidebar.number_input("Debit Keluar (Liter/menit)", min_value=0.0, value=50.0, step=10.0)

# FUNGSI KONVERSI SATUAN
def lpm_to_m3s(lpm):
    """
    Mengubah satuan liter per menit menjadi meter kubik per detik
    """
    return (lpm * 0.001) / 60

q_in = lpm_to_m3s(inlet_lpm)
q_out = lpm_to_m3s(outlet_lpm)

# PERHITUNGAN DASAR TANGKI

# luas alas tangki
tank_area = math.pi * tank_radius**2

# volume maksimum tangki
tank_volume = tank_area * tank_height

# informasi kapasitas tangki
col1, col2, col3 = st.columns(3)

col1.metric("Luas Alas Tangki", f"{tank_area:.2f} m²")
col2.metric("Volume Maksimum", f"{tank_volume:.2f} m³", f"{tank_volume*1000:.0f} Liter")
col3.metric(
    "Perbandingan Debit",
    f"{inlet_lpm/outlet_lpm if outlet_lpm>0 else '∞'} : 1",
    help="Perbandingan debit air masuk terhadap debit keluar"
)

st.divider()

# TAB MENU SIMULASI
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "1. Waktu Pengisian",
    "2. Waktu Pengosongan",
    "3. Grafik Ketinggian Air",
    "4. Simulasi Dinamis",
    "5. Perhitungan Ukuran Tangki"
])
# TAB 1 : WAKTU MENGISI TANGKI
with tab1:

    st.header("⏱️ Estimasi Waktu Pengisian")

    if q_in > 0:

        time_fill_sec = tank_volume / q_in
        time_fill_hour = time_fill_sec / 3600

        st.success(
            f"Tangki akan penuh dalam waktu **{time_fill_hour:.2f} jam** "
            f"({time_fill_sec:.0f} detik)."
        )

        st.info(f"""
        **Detail Perhitungan**
        - Volume tangki : {tank_volume:.2f} m³  
        - Debit masuk : {q_in:.5f} m³/detik  
        - Rumus : t = V / Q
        """)

    else:
        st.error("Debit masuk bernilai 0 sehingga tangki tidak akan terisi.")

# TAB 2 : WAKTU MENGOSONGKAN TANGKI
with tab2:

    st.header("⏳ Estimasi Waktu Pengosongan")

    if q_out > 0:

        time_empty_sec = tank_volume / q_out
        time_empty_hour = time_empty_sec / 3600

        st.warning(
            f"Waktu yang diperlukan untuk mengosongkan tangki adalah "
            f"**{time_empty_hour:.2f} jam** ({time_empty_sec:.0f} detik)."
        )

        st.info(f"""
        **Detail Perhitungan**
        - Volume tangki : {tank_volume:.2f} m³  
        - Debit keluar : {q_out:.5f} m³/detik  
        - Rumus : t = V / Q
        """)

    else:
        st.info("Debit keluar bernilai 0 sehingga air tidak akan berkurang.")

# TAB 3 : GRAFIK KETINGGIAN AIR
with tab3:

    st.header("📈 Grafik Perubahan Ketinggian Air")

    durasi_jam = 10
    t = np.linspace(0, durasi_jam*3600, 500)

    # proses pengisian
    h_fill = (q_in/tank_area) * t
    h_fill = np.clip(h_fill, 0, tank_height)

    # proses pengosongan
    h_empty = tank_height - (q_out/tank_area)*t
    h_empty = np.clip(h_empty, 0, tank_height)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=t/3600,
        y=h_fill,
        mode='lines',
        name="Pengisian",
        line=dict(color="blue", width=3)
    ))

    fig.add_trace(go.Scatter(
        x=t/3600,
        y=h_empty,
        mode='lines',
        name="Pengosongan",
        line=dict(color="red", width=3, dash="dash")
    ))

    fig.update_layout(
        title="Perubahan Ketinggian Air terhadap Waktu",
        xaxis_title="Waktu (Jam)",
        yaxis_title="Ketinggian Air (m)",
        yaxis_range=[0, tank_height+0.5]
    )

    st.plotly_chart(fig, use_container_width=True)

# TAB 4 : SIMULASI DINAMIS
with tab4:

    st.header("🔄 Simulasi Pengisian dan Penggunaan Air")

    dt = 60
    steps = int(24*3600/dt)

    time_log = []
    height_log = []
    volume_log = []

    current_height = tank_height/2

    for i in range(steps):

        current_time = i*dt/3600

        dV = (q_in-q_out)*dt
        dh = dV/tank_area

        current_height += dh

        if current_height < 0:
            current_height = 0
        elif current_height > tank_height:
            current_height = tank_height

        time_log.append(current_time)
        height_log.append(current_height)
        volume_log.append(current_height*tank_area)

    df = pd.DataFrame({
        "Time": time_log,
        "Height": height_log,
        "Volume": volume_log
    })

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df["Time"],
        y=df["Height"],
        mode='lines',
        fill='tozeroy',
        name="Ketinggian Air"
    ))

    fig.add_hline(y=tank_height, line_dash="dot")
    fig.add_hline(y=0, line_dash="dot")

    fig.update_layout(
        title="Perubahan Ketinggian Air Selama 24 Jam",
        xaxis_title="Waktu (Jam)",
        yaxis_title="Ketinggian (m)"
    )

    st.plotly_chart(fig, use_container_width=True)

# TAB 5 : PERHITUNGAN UKURAN TANGKI
with tab5:

    st.header("📐 Rekomendasi Ukuran Tangki")

    col1, col2 = st.columns(2)

    with col1:
        daily_need = st.number_input("Kebutuhan Air per Hari (Liter)", 100, value=5000, step=100)
        safety = st.slider("Safety Factor", 1.0, 2.0, 1.2)

    with col2:

        required_liter = daily_need * safety
        required_m3 = required_liter / 1000

        st.metric(
            "Volume Tangki Disarankan",
            f"{required_m3:.2f} m³",
            f"{required_liter:,.0f} Liter"
        )

        radius_opt = (required_m3/(2*math.pi))**(1/3)
        height_opt = 2*radius_opt

        st.write("### Dimensi yang Disarankan")
        st.write(f"Jari-jari : {radius_opt:.2f} m")
        st.write(f"Tinggi : {height_opt:.2f} m")

    st.info("""
    **Catatan:**
    - Tangki terlalu besar meningkatkan biaya dan risiko air tidak bersirkulasi.
    - Tangki terlalu kecil membuat pompa bekerja terlalu sering.
    - Kapasitas ideal biasanya sekitar 1–1.5 kali kebutuhan air harian.
    """)