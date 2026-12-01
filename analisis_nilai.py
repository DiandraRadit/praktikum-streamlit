import streamlit as st
import pandas as pd

st.set_page_config(page_title="Analisis Nilai Mahasiswa", layout="wide")
st.title("Analisis Nilai Mahasiswa")

@st.cache_data
def load_data(path):
    return pd.read_csv(path)

try:
    df = load_data("nilai.csv")
except FileNotFoundError:
    st.error("Berkas nilai.csv tidak ditemukan. Letakkan satu folder dengan analisis_nilai.py.")
    st.stop()

required = {"nim", "nama", "prodi", "semester", "nilai_uts", "nilai_uas"}
if not required.issubset(df.columns):
    st.error(f"Kolom wajib tidak lengkap. Kolom yang diperlukan: {', '.join(sorted(required))}")
    st.stop()

for col in ["nilai_uts", "nilai_uas"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.dropna(subset=["nilai_uts", "nilai_uas"]).copy()
df["nilai_akhir"] = df["nilai_uts"] * 0.40 + df["nilai_uas"] * 0.60

pilihan_prodi = st.multiselect(
    "Filter program studi",
    options=sorted(df["prodi"].dropna().unique()),
    default=sorted(df["prodi"].dropna().unique())
)
hasil = df[df["prodi"].isin(pilihan_prodi)]

if hasil.empty:
    st.warning("Tidak ada data untuk program studi yang dipilih.")
    st.stop()

rata = hasil["nilai_akhir"].mean()
tertinggi = hasil["nilai_akhir"].max()
persen_lulus = (hasil["nilai_akhir"].ge(60).mean()) * 100

c1, c2, c3 = st.columns(3)
c1.metric("Rata-rata Nilai Akhir", f"{rata:.2f}")
c2.metric("Nilai Tertinggi", f"{tertinggi:.2f}")
c3.metric("Nilai Akhir ≥ 60", f"{persen_lulus:.1f}%")

st.subheader("Rata-rata Nilai Akhir per Program Studi")
rata_prodi = hasil.groupby("prodi")["nilai_akhir"].mean().sort_values(ascending=False)
st.bar_chart(rata_prodi)

st.subheader("Distribusi Nilai Akhir")
interval = pd.cut(hasil["nilai_akhir"], bins=8, include_lowest=True)
histogram = interval.value_counts().sort_index()
histogram.index = histogram.index.astype(str)
st.bar_chart(histogram, x_label="Rentang Nilai Akhir", y_label="Jumlah Mahasiswa")

st.subheader("Data Mahasiswa")
st.dataframe(hasil, use_container_width=True, hide_index=True)
