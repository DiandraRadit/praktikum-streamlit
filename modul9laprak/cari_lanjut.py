import streamlit as st
import pandas as pd

st.set_page_config(page_title="Pencarian Lanjutan", layout="wide")
st.title("Pencarian Data Penjualan")

@st.cache_data
def load_data(path):
    df = pd.read_csv(path)
    if "total" not in df.columns and {"jumlah", "harga_satuan"}.issubset(df.columns):
        df["total"] = df["jumlah"] * df["harga_satuan"]
    return df

try:
    df = load_data("penjualan.csv")
except FileNotFoundError:
    st.error("Berkas penjualan.csv tidak ditemukan. Letakkan satu folder dengan cari_lanjut.py.")
    st.stop()

if "harga_satuan" not in df.columns:
    st.error("Kolom harga_satuan tidak ditemukan pada penjualan.csv.")
    st.stop()

df["harga_satuan"] = pd.to_numeric(df["harga_satuan"], errors="coerce")
df = df.dropna(subset=["harga_satuan"])

kata = st.text_input("Kata kunci (pisahkan beberapa kata dengan koma)",
                     placeholder="contoh: buku, pulpen, tas")
harga_min = float(df["harga_satuan"].min())
harga_max = float(df["harga_satuan"].max())
if harga_min == harga_max:
    rentang = (harga_min, harga_max)
else:
    rentang = st.slider("Rentang harga satuan (Rp)", min_value=harga_min,
                        max_value=harga_max, value=(harga_min, harga_max))

hasil = df[df["harga_satuan"].between(rentang[0], rentang[1])].copy()

kata_kunci = [k.strip() for k in kata.split(",") if k.strip()]
if kata_kunci:
    kolom_teks = hasil.select_dtypes(include=["object", "string"]).columns
    teks = hasil[kolom_teks].fillna("").astype(str).agg(" ".join, axis=1)
    cocok = pd.Series(False, index=hasil.index)
    for item in kata_kunci:
        cocok |= teks.str.contains(item, case=False, regex=False, na=False)
    hasil = hasil[cocok]

st.metric("Jumlah hasil pencarian", len(hasil))
st.dataframe(hasil, use_container_width=True, hide_index=True)

csv = hasil.to_csv(index=False).encode("utf-8-sig")
st.download_button("Unduh hasil sebagai CSV", data=csv,
                   file_name="hasil_pencarian.csv", mime="text/csv")
