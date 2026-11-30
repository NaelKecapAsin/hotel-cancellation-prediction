import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent


@st.cache_resource
def muat():
    model = joblib.load(ROOT / "models" / "model.joblib")
    with open(ROOT / "models" / "defaults.json") as f:
        info = json.load(f)
    return model, info


model, info = muat()
defaults, kolom, opsi = info["defaults"], info["kolom"], info["opsi"]

st.title("Prediksi Pembatalan Booking Hotel")
st.caption("Tugas UAS Kecerdasan Buatan - Kelompok 10")

c1, c2 = st.columns(2)
with c1:
    hotel = st.selectbox("Tipe hotel", opsi["hotel"])
    lead_time = st.number_input("Lead time (hari sebelum check-in)", 0, 700, 60)
    deposit = st.selectbox("Tipe deposit", opsi["deposit_type"])
    segmen = st.selectbox("Segmen pasar", opsi["market_segment"])
    pelanggan = st.selectbox("Tipe pelanggan", opsi["customer_type"])
with c2:
    dewasa = st.number_input("Jumlah dewasa", 1, 10, 2)
    anak = st.number_input("Jumlah anak", 0, 10, 0)
    malam_wk = st.number_input("Malam akhir pekan", 0, 20, 1)
    malam_wd = st.number_input("Malam hari kerja", 0, 30, 2)
    adr = st.number_input("Tarif rata-rata per malam (ADR)", 0.0, 1000.0, 100.0)
    permintaan = st.number_input("Jumlah permintaan khusus", 0, 5, 0)

if st.button("Prediksi"):
    data = dict(defaults)
    data.update({
        "hotel": hotel, "lead_time": lead_time, "deposit_type": deposit,
        "market_segment": segmen, "customer_type": pelanggan,
        "adults": dewasa, "children": anak,
        "stays_in_weekend_nights": malam_wk, "stays_in_week_nights": malam_wd,
        "adr": adr, "total_of_special_requests": permintaan,
    })
    baris = pd.DataFrame([data])[kolom]
    peluang = model.predict_proba(baris)[0][1]

    st.metric("Peluang dibatalkan", f"{peluang:.1%}")
    if peluang >= 0.5:
        st.error("Berisiko batal")
    else:
        st.success("Cenderung aman")