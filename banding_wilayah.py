import streamlit as st
import pandas as pd

st.set_page_config(page_title="Perbandingan Wilayah", layout="wide")
st.title("Perbandingan Omzet Antarwilayah")

@st.cache_data
def load_data(path):
    df = pd.read_csv(path, parse_dates=["tanggal"])
    if "total" not in df.columns:
        df["total"] = df["jumlah"] * df["harga_satuan"]
    return df

try:
    df = load_data("penjualan.csv")
except FileNotFoundError:
    st.error("Berkas penjualan.csv tidak ditemukan. Letakkan satu folder dengan banding_wilayah.py.")
    st.stop()

required = {"tanggal", "wilayah", "total"}
if not required.issubset(df.columns):
    st.error("CSV harus memiliki kolom tanggal, wilayah, dan total (atau jumlah serta harga_satuan).")
    st.stop()

df["total"] = pd.to_numeric(df["total"], errors="coerce")
df = df.dropna(subset=["tanggal", "wilayah", "total"])
wilayah_list = sorted(df["wilayah"].dropna().unique())

if len(wilayah_list) < 2:
    st.error("Diperlukan minimal dua wilayah pada penjualan.csv.")
    st.stop()

col_a, col_b = st.columns(2)
with col_a:
    wilayah_a = st.selectbox("Wilayah pertama", wilayah_list, index=0)
with col_b:
    wilayah_b = st.selectbox("Wilayah kedua", wilayah_list, index=1)

if wilayah_a == wilayah_b:
    st.warning("Pilih dua wilayah yang berbeda.")
    st.stop()

omzet_a = df.loc[df["wilayah"] == wilayah_a, "total"].sum()
omzet_b = df.loc[df["wilayah"] == wilayah_b, "total"].sum()
selisih = abs(omzet_a - omzet_b)

k1, k2, k3 = st.columns(3)
k1.metric(f"Omzet {wilayah_a}", f"Rp{omzet_a:,.0f}")
k2.metric(f"Omzet {wilayah_b}", f"Rp{omzet_b:,.0f}")
k3.metric("Selisih Omzet", f"Rp{selisih:,.0f}",
          delta=f"{wilayah_a} lebih tinggi" if omzet_a > omzet_b else f"{wilayah_b} lebih tinggi")

st.subheader("Perbandingan Omzet Bulanan")
df["bulan"] = df["tanggal"].dt.to_period("M").dt.to_timestamp()
bulanan = (df[df["wilayah"].isin([wilayah_a, wilayah_b])]
           .groupby(["bulan", "wilayah"])["total"].sum()
           .unstack(fill_value=0)
           .reindex(columns=[wilayah_a, wilayah_b], fill_value=0))
st.line_chart(bulanan, x_label="Bulan", y_label="Omzet (Rp)")
