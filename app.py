import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- Konfigurasi Halaman ---
st.set_page_config(
    page_title="Eksplorasi Suhu Maksimum Australia",
    page_icon="🌡️",
    layout="wide"
)

# --- Load Data ---
@st.cache_data
def load_data():
    df = pd.read_csv("AustralianAverageMaxTemp.csv")
    return df

df = load_data()

# --- Header & Deskripsi ---
st.title("🌡️ Eksplorasi Rata-rata Suhu Maksimum Australia (1975–2019)")
st.markdown("""
Aplikasi interaktif ini menyajikan analisis tren temperatur rata-rata maksimum di berbagai stasiun cuaca Australia,
mencakup persebaran geografis, tren tahunan, serta korelasi antar variabel lingkungan (elevasi dan garis lintang).
""")

# --- Sidebar: Filter Interaktif ---
st.sidebar.header("🔍 Filter Data")

# Filter Rentang Tahun
min_year = int(df["Year"].min())
max_year = int(df["Year"].max())
selected_years = st.sidebar.slider(
    "Pilih Rentang Tahun:",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# Filter Stasiun Cuaca
all_stations = sorted(df["name"].unique().tolist())
selected_stations = st.sidebar.multiselect(
    "Pilih Stasiun Cuaca:",
    options=all_stations,
    default=all_stations[:5],
    help="Pilih satu atau beberapa stasiun untuk perbandingan detail."
)

# Terapkan Filter
df_filtered = df[(df["Year"] >= selected_years[0]) & (df["Year"] <= selected_years[1])]
if selected_stations:
    df_station_filtered = df_filtered[df_filtered["name"].isin(selected_stations)]
else:
    df_station_filtered = df_filtered

# --- Ringkasan KPI Metrik ---
st.subheader("📌 Ringkasan Data")
col1, col2, col3, col4 = st.columns(4)

with col1:
    avg_temp = df_filtered["Temp"].mean()
    st.metric("Rata-rata Suhu", f"{avg_temp:.2f} °C")

with col2:
    max_temp_record = df_filtered.loc[df_filtered["Temp"].idxmax()]
    st.metric("Suhu Tertinggi", f"{max_temp_record['Temp']:.2f} °C", f"{max_temp_record['name']} ({max_temp_record['Year']})")

with col3:
    min_temp_record = df_filtered.loc[df_filtered["Temp"].idxmin()]
    st.metric("Suhu Terendah", f"{min_temp_record['Temp']:.2f} °C", f"{min_temp_record['name']} ({min_temp_record['Year']})")

with col4:
    total_stations = df_filtered["name"].nunique()
    st.metric("Jumlah Stasiun Aktif", f"{total_stations} stasiun")

st.markdown("---")

# --- Tab Layout Visualisasi ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Tren Suhu", 
    "🗺️ Peta Persebaran", 
    "🔬 Korelasi & Distribusi", 
    "📋 Data Mentah & Unduh"
])

# TAB 1: Tren Suhu
with tab1:
    st.subheader("Tren Suhu Rata-rata dari Tahun ke Tahun")
    
    col_t1, col_t2 = st.columns([3, 1])
    with col_t2:
        chart_view = st.radio(
            "Tampilan Tren:",
            ["Rata-rata Nasional per Tahun", "Perbandingan Antar Stasiun Terpilih"]
        )
    
    with col_t1:
        if chart_view == "Rata-rata Nasional per Tahun":
            yearly_avg = df_filtered.groupby("Year")["Temp"].agg(["mean", "min", "max"]).reset_index()
            fig_trend = px.line(
                yearly_avg,
                x="Year",
                y="mean",
                title=f"Tren Suhu Rata-rata Nasional ({selected_years[0]} - {selected_years[1]})",
                labels={"mean": "Rata-rata Suhu Maks (°C)", "Year": "Tahun"},
                markers=True
            )
            # Area pita rentang nilai minimum - maksimum
            fig_trend.add_trace(go.Scatter(
                x=yearly_avg["Year"],
                y=yearly_avg["max"],
                mode='lines',
                line=dict(width=0),
                showlegend=False,
                name='Max'
            ))
            fig_trend.add_trace(go.Scatter(
                x=yearly_avg["Year"],
                y=yearly_avg["min"],
                mode='lines',
                line=dict(width=0),
                fill='tonexty',
                fillcolor='rgba(255, 100, 100, 0.15)',
                name='Rentang Suhu (Min - Max)'
            ))
            fig_trend.update_layout(hovermode="x unified")
            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            if df_station_filtered.empty:
                st.warning("Silakan pilih minimal satu stasiun di sidebar.")
            else:
                fig_stations = px.line(
                    df_station_filtered,
                    x="Year",
                    y="Temp",
                    color="name",
                    markers=True,
                    title=f"Perbandingan Tren Suhu Antar Stasiun ({selected_years[0]} - {selected_years[1]})",
                    labels={"Temp": "Suhu Maksimum (°C)", "Year": "Tahun", "name": "Stasiun"}
                )
                fig_stations.update_layout(hovermode="x unified")
                st.plotly_chart(fig_stations, use_container_width=True)

# TAB 2: Peta Persebaran Geografis
with tab2:
    st.subheader("Distribusi Geografis Stasiun & Suhu Rata-rata")
    
    station_geo = df_filtered.groupby(["name", "lat", "long", "elev"])["Temp"].mean().reset_index()
    
    fig_map = px.scatter_geo(
        station_geo,
        lat="lat",
        lon="long",
        color="Temp",
        size="elev",
        hover_name="name",
        hover_data={"lat": ":.2f", "long": ":.2f", "elev": ":.1f m", "Temp": ":.2f °C"},
        color_continuous_scale="Turbo",
        title="Peta Suhu Rata-rata & Ketinggian Stasiun di Australia",
        scope="world",
        labels={"Temp": "Rata-rata Suhu (°C)", "elev": "Elevasi (m)"}
    )
    
    fig_map.update_geos(
        fitbounds="locations",
        showcountries=True,
        showcoastlines=True,
        showland=True,
        landcolor="rgb(243, 243, 243)",
        countrycolor="rgb(204, 204, 204)"
    )
    fig_map.update_layout(margin={"r":0,"t":40,"l":0,"b":0})
    st.plotly_chart(fig_map, use_container_width=True)
    st.caption("ℹ️ Catatan: Ukuran lingkaran menggambarkan elevasi (ketinggian dpl) stasiun cuaca.")

# TAB 3: Korelasi & Analisis Faktor Lingkungan
with tab3:
    st.subheader("Hubungan Suhu dengan Garis Lintang & Elevasi")
    
    col_corr1, col_corr2 = st.columns(2)
    
    station_summary = df_filtered.groupby("name").agg({
        "lat": "first",
        "long": "first",
        "elev": "first",
        "Temp": "mean"
    }).reset_index()
    
    with col_corr1:
        fig_lat = px.scatter(
            station_summary,
            x="lat",
            y="Temp",
            trendline="ols",
            hover_name="name",
            title="Pengaruh Garis Lintang (Latitude) terhadap Suhu",
            labels={"lat": "Garis Lintang (Latitude)", "Temp": "Rata-rata Suhu (°C)"},
            color="Temp",
            color_continuous_scale="Reds"
        )
        st.plotly_chart(fig_lat, use_container_width=True)
        st.info("💡 **Insight Latitude:** Semakin ke selatan (latitude semakin negatif menjauhi khatulistiwa), suhu rata-rata menurun secara signifikan.")

    with col_corr2:
        fig_elev = px.scatter(
            station_summary,
            x="elev",
            y="Temp",
            trendline="ols",
            hover_name="name",
            title="Pengaruh Ketinggian (Elevation) terhadap Suhu",
            labels={"elev": "Elevasi (meter dpl)", "Temp": "Rata-rata Suhu (°C)"},
            color="Temp",
            color_continuous_scale="Teal"
        )
        st.plotly_chart(fig_elev, use_container_width=True)
        st.info("💡 **Insight Elevasi:** Stasiun di dataran tinggi umumnya mencatatkan suhu rata-rata yang lebih sejuk.")

    st.subheader("Distribusi Nilai Suhu")
    fig_hist = px.histogram(
        df_filtered,
        x="Temp",
        nbins=40,
        marginal="box",
        title="Distribusi Seluruh Observasi Suhu",
        labels={"Temp": "Suhu Maksimum (°C)"},
        color_discrete_sequence=["#ff7f0e"]
    )
    st.plotly_chart(fig_hist, use_container_width=True)

# TAB 4: Data Mentah & Ekspor
with tab4:
    st.subheader("Eksplorasi Data Tabular")
    st.write(f"Menampilkan **{len(df_station_filtered)}** baris data hasil filter:")
    st.dataframe(df_station_filtered, use_container_width=True)
    
    csv_data = df_station_filtered.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Unduh Data Terfilter (.csv)",
        data=csv_data,
        file_name="australian_temp_filtered.csv",
        mime="text/csv"
    )