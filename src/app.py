import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"

st.set_page_config(
    page_title="Prediksi Pembatalan Booking Hotel",
    page_icon="🛎️",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Gaya visual
# Palet: laguna (hero), batu kapur (halaman), linen (kartu), kuningan (detail)
# Huruf: Bodoni Moda (judul dan angka), Figtree (teks)
# ---------------------------------------------------------------------------
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bodoni+Moda:opsz,wght@6..96,500;6..96,600&family=Figtree:wght@400;500;600&display=swap');

:root {
  --lagoon: #14343A;
  --lagoon-2: #1F4A52;
  --page: #E8E5DC;
  --linen: #FBFAF6;
  --ink: #1C2A2D;
  --muted: #5E6B6D;
  --brass: #A98450;
  --sage: #3E7A66;
  --amber: #B8862F;
  --risk: #9E3B38;
  --line: #D3CEC0;
  --serif: 'Bodoni Moda', Georgia, 'Times New Roman', serif;
  --sans: 'Figtree', system-ui, -apple-system, 'Segoe UI', sans-serif;
}

html, body, .stApp, [data-testid="stAppViewContainer"] {
  background: var(--page);
  color: var(--ink);
  font-family: var(--sans);
}
[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stMainBlockContainer"], .block-container {
  max-width: 1180px;
  padding-top: 1.5rem;
  padding-bottom: 4rem;
}

/* Hero */
.hero {
  display: flex;
  justify-content: space-between;
  align-items: stretch;
  background: var(--lagoon);
  color: var(--linen);
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 1.5rem;
}
.hero-text { padding: 3rem 3rem 2.6rem; max-width: 640px; }
.hero h1 {
  font-family: var(--serif);
  font-weight: 500;
  font-size: clamp(2rem, 4.2vw, 3.1rem);
  line-height: 1.12;
  letter-spacing: -0.01em;
  margin: 0 0 1rem;
  padding: 0 !important;
  color: var(--linen);
}
.hero p { color: #C9D6D3; font-size: 1.05rem; line-height: 1.6; max-width: 46ch; margin: 0 0 1.4rem; }
.hero .credit { font-size: 0.9rem; color: var(--brass); margin: 0; }
.hero-art { width: 300px; flex: none; align-self: flex-end; margin-right: 2.5rem; }
.hero-art svg { display: block; width: 100%; height: auto; }

/* Judul bagian dalam form */
.section-title {
  font-family: var(--serif);
  font-size: 1.25rem;
  font-weight: 500;
  margin: 1.2rem 0 0.15rem;
}
.section-title:first-child { margin-top: 0; }
.section-note { color: var(--muted); font-size: 0.92rem; margin: 0 0 0.7rem; }

/* Form dan input */
[data-testid="stForm"] {
  background: var(--linen);
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 1.6rem 1.8rem;
}
[data-testid="stWidgetLabel"] p { font-size: 0.9rem; font-weight: 500; color: var(--ink); }
div[data-baseweb="select"] > div,
[data-testid="stNumberInput"] div[data-baseweb="input"] {
  background: #fff;
  border-radius: 4px;
  border-color: var(--line);
}
[data-testid="stFormSubmitButton"] button {
  width: 100%;
  background: var(--lagoon);
  border: 0;
  border-radius: 4px;
  padding: 0.7rem 1.6rem;
}
[data-testid="stFormSubmitButton"] button p { color: var(--linen); font-weight: 600; }
[data-testid="stFormSubmitButton"] button:hover { background: var(--lagoon-2); }
[data-testid="stFormSubmitButton"] button:focus-visible { outline: 3px solid var(--brass); outline-offset: 2px; }

/* Tab */
button[data-baseweb="tab"] p { font-family: var(--sans); font-weight: 600; font-size: 1rem; }
[data-baseweb="tab-highlight"] { background: var(--brass); }
[data-testid="stMetricValue"] { font-family: var(--serif); }

/* Folio reservasi */
.folio {
  position: relative;
  background: var(--linen);
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 1.6rem 1.7rem 1.4rem;
}
.folio-empty { border-style: dashed; color: var(--muted); }
.folio-empty p { margin: 0.6rem 0 0; line-height: 1.6; }
.folio-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.1rem; }
.folio-name { font-family: var(--serif); font-size: 1.2rem; font-weight: 500; color: var(--ink); }
.folio-sub { font-size: 0.9rem; color: var(--muted); margin-top: 0.15rem; }
.keycard { width: 58px; height: 36px; border-radius: 5px; background: var(--tone); position: relative; flex: none; }
.keycard::before { content: ""; position: absolute; left: 0; right: 0; top: 10px; height: 7px; background: rgba(0, 0, 0, 0.35); }
.keycard::after { content: ""; position: absolute; right: 8px; bottom: 6px; width: 9px; height: 9px; border-radius: 50%; background: rgba(255, 255, 255, 0.85); }
.pct { font-family: var(--serif); font-size: 3.6rem; font-weight: 500; line-height: 1; color: var(--tone); }
.pct-label { margin-top: 0.4rem; font-size: 0.95rem; color: var(--ink); }
.meter {
  position: relative;
  height: 8px;
  border-radius: 4px;
  margin: 1.2rem 0 0.45rem;
  background: linear-gradient(90deg, var(--sage) 0 35%, var(--amber) 35% 60%, var(--risk) 60% 100%);
}
.meter i {
  position: absolute;
  top: -5px;
  width: 4px;
  height: 18px;
  border-radius: 2px;
  background: var(--ink);
  transform: translateX(-2px);
  animation: slide 0.9s cubic-bezier(0.2, 0.7, 0.2, 1);
}
@keyframes slide { from { left: 0; } }
.meter-scale { display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--muted); }
.perf { position: relative; border-top: 2px dashed var(--line); margin: 1.4rem -1.7rem 1.2rem; }
.perf::before, .perf::after {
  content: "";
  position: absolute;
  top: -11px;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--page);
  border: 1px solid var(--line);
}
.perf::before { left: -11px; }
.perf::after { right: -11px; }
.rows { display: grid; grid-template-columns: 1fr auto; gap: 0.55rem 1rem; margin: 0; font-size: 0.95rem; }
.rows dt { color: var(--muted); }
.rows dd { margin: 0; font-weight: 600; text-align: right; }
.advice { border-left: 3px solid var(--tone); padding: 0.3rem 0 0.3rem 0.9rem; margin-top: 1.2rem; font-size: 0.95rem; line-height: 1.55; }
.folio-note { margin: 1.1rem 0 0; font-size: 0.82rem; line-height: 1.5; color: var(--muted); }

@media (max-width: 760px) {
  .hero-art { display: none; }
  .hero-text { padding: 2rem 1.5rem; }
}
@media (prefers-reduced-motion: reduce) {
  .meter i { animation: none; }
}
"""
st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Model dan data
# ---------------------------------------------------------------------------
@st.cache_resource
def muat():
    model = joblib.load(MODELS / "model.joblib")
    with open(MODELS / "defaults.json") as f:
        info = json.load(f)
    return model, info


model, info = muat()
defaults, kolom, opsi = info["defaults"], info["kolom"], info["opsi"]

NAMA_MAKAN = {
    "BB": "Sarapan (BB)",
    "HB": "Sarapan dan makan malam (HB)",
    "FB": "Tiga kali makan (FB)",
    "SC": "Tanpa paket makan (SC)",
    "Undefined": "Tidak ditentukan",
}


def pilih(wadah, nama_kolom, label, fmt=None):
    pilihan = opsi[nama_kolom]
    awal = pilihan.index(defaults[nama_kolom]) if defaults[nama_kolom] in pilihan else 0
    return wadah.selectbox(label, pilihan, index=awal, format_func=fmt or str)


def euro(x):
    return "€" + f"{x:,.0f}".replace(",", ".")


def tingkat(p):
    """Ambang risiko ini aturan kelompok untuk membaca peluang, bukan keluaran model."""
    if p < 0.35:
        return (
            "Risiko rendah",
            "var(--sage)",
            "Pertahankan reservasi seperti biasa. Tidak perlu tindakan khusus.",
        )
    if p < 0.60:
        return (
            "Risiko sedang",
            "var(--amber)",
            "Kirim pesan pengingat beberapa hari sebelum kedatangan dan minta konfirmasi ulang.",
        )
    return (
        "Risiko tinggi",
        "var(--risk)",
        "Hubungi tamu untuk konfirmasi ulang. Pertimbangkan deposit, dan jual ulang kamar bila tamu tidak merespons.",
    )


def fasad_hotel():
    jendela = []
    for baris in range(6):
        for kol in range(5):
            x = 38 + kol * 46
            y = 40 + baris * 36
            nyala = (baris * 3 + kol * 5) % 4 == 0
            warna = "#E9C98A" if nyala else "#2B5660"
            jendela.append(f'<rect x="{x}" y="{y}" width="26" height="22" rx="2" fill="{warna}"/>')
    return (
        '<svg viewBox="0 0 300 300" role="img" aria-label="Ilustrasi fasad hotel" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<rect x="20" y="20" width="260" height="280" fill="#1F4A52"/>'
        '<rect x="14" y="14" width="272" height="8" fill="#A98450"/>'
        + "".join(jendela)
        + '<rect x="110" y="258" width="80" height="42" fill="#14343A"/>'
        '<path d="M96 258h108v-8H96z" fill="#A98450"/>'
        "</svg>"
    )


def html_folio(h):
    label, warna, saran = tingkat(h["p"])
    posisi = min(max(h["p"] * 100, 1), 99)
    baris = [
        ("Lead time", f"{h['lead_time']} hari"),
        ("Lama menginap", f"{h['malam']} malam"),
        ("Tarif rata-rata per malam", euro(h["adr"])),
        ("Perkiraan nilai menginap", euro(h["nilai"])),
        ("Pendapatan yang berisiko hilang", euro(h["nilai"] * h["p"])),
    ]
    dl = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in baris)
    return (
        f'<div class="folio" style="--tone:{warna}">'
        '<div class="folio-top"><div>'
        '<div class="folio-name">Folio reservasi</div>'
        f'<div class="folio-sub">{h["hotel"]}</div>'
        '</div><div class="keycard" aria-hidden="true"></div></div>'
        f'<div class="pct">{h["p"]:.0%}</div>'
        f'<div class="pct-label">peluang dibatalkan. {label}.</div>'
        f'<div class="meter"><i style="left:{posisi}%"></i></div>'
        '<div class="meter-scale"><span>Aman</span><span>Sedang</span><span>Berisiko</span></div>'
        '<div class="perf"></div>'
        f'<dl class="rows">{dl}</dl>'
        f'<div class="advice"><strong>Saran untuk staf.</strong> {saran}</div>'
        '<p class="folio-note">Ini perkiraan dari pola data historis. Model tidak membaca alasan pribadi '
        "tamu, jadi keputusan akhir tetap ada di staf hotel.</p>"
        "</div>"
    )


KOSONG = (
    '<div class="folio folio-empty">'
    '<div class="folio-name">Folio reservasi</div>'
    "<p>Belum ada reservasi yang dicek. Isi data di sebelah kiri, lalu pilih Cek risiko pembatalan.</p>"
    "</div>"
)

# ---------------------------------------------------------------------------
# Hero
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="hero"><div class="hero-text">'
    "<h1>Booking mana yang akan benar-benar menginap?</h1>"
    "<p>Masukkan data satu reservasi. Model memperkirakan peluang pembatalannya, supaya tim front "
    "office tahu tamu mana yang perlu dihubungi lebih dulu.</p>"
    '<p class="credit">Tugas UAS Kecerdasan Buatan, Kelompok 10</p>'
    f'</div><div class="hero-art">{fasad_hotel()}</div></div>',
    unsafe_allow_html=True,
)

tab_cek, tab_model = st.tabs(["Cek reservasi", "Tentang model"])

# ---------------------------------------------------------------------------
# Tab 1: formulir dan hasil
# ---------------------------------------------------------------------------
with tab_cek:
    kiri, kanan = st.columns([3, 2], gap="large")

    with kiri:
        with st.form("booking"):
            st.markdown(
                '<p class="section-title">Menginap</p>'
                '<p class="section-note">Kapan dan berapa lama tamu menginap.</p>',
                unsafe_allow_html=True,
            )
            a, b = st.columns(2)
            hotel = pilih(a, "hotel", "Tipe hotel")
            lead_time = b.number_input("Lead time (hari sebelum check-in)", 0, 700, 60)
            c, d = st.columns(2)
            malam_wk = c.number_input("Malam akhir pekan", 0, 20, 1)
            malam_wd = d.number_input("Malam hari kerja", 0, 30, 2)

            st.markdown(
                '<p class="section-title">Tamu</p>'
                '<p class="section-note">Siapa yang datang dan seberapa spesifik permintaannya.</p>',
                unsafe_allow_html=True,
            )
            e, f = st.columns(2)
            dewasa = e.number_input("Jumlah dewasa", 1, 10, 2)
            anak = f.number_input("Jumlah anak", 0, 10, 0)
            g, h2 = st.columns(2)
            permintaan = g.number_input("Jumlah permintaan khusus", 0, 5, 0)
            langganan = h2.checkbox("Tamu langganan", value=False)

            st.markdown(
                '<p class="section-title">Ketentuan booking</p>'
                '<p class="section-note">Cara tamu memesan dan membayar.</p>',
                unsafe_allow_html=True,
            )
            i, j = st.columns(2)
            deposit = pilih(i, "deposit_type", "Tipe deposit")
            segmen = pilih(j, "market_segment", "Segmen pasar")
            k, l = st.columns(2)
            pelanggan = pilih(k, "customer_type", "Tipe pelanggan")
            makan = pilih(l, "meal", "Paket makan", lambda x: NAMA_MAKAN.get(x, x))
            adr = st.number_input("Tarif rata-rata per malam (ADR, euro)", 0.0, 1000.0, 100.0)

            kirim = st.form_submit_button("Cek risiko pembatalan")

    pesan_error = None
    if kirim:
        malam = int(malam_wk + malam_wd)
        if malam == 0:
            pesan_error = "Isi minimal satu malam menginap, di malam akhir pekan atau hari kerja."
        else:
            data = dict(defaults)
            data.update(
                {
                    "hotel": hotel,
                    "lead_time": lead_time,
                    "deposit_type": deposit,
                    "market_segment": segmen,
                    "customer_type": pelanggan,
                    "meal": makan,
                    "adults": dewasa,
                    "children": anak,
                    "is_repeated_guest": 1 if langganan else 0,
                    "stays_in_weekend_nights": malam_wk,
                    "stays_in_week_nights": malam_wd,
                    "adr": adr,
                    "total_of_special_requests": permintaan,
                }
            )
            baris = pd.DataFrame([data])[kolom]
            peluang = float(model.predict_proba(baris)[0][1])
            st.session_state["hasil"] = {
                "p": peluang,
                "hotel": hotel,
                "lead_time": int(lead_time),
                "malam": malam,
                "adr": float(adr),
                "nilai": float(adr) * malam,
            }

    with kanan:
        if pesan_error:
            st.error(pesan_error)
        hasil = st.session_state.get("hasil")
        st.markdown(html_folio(hasil) if hasil else KOSONG, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Tab 2: informasi model untuk presentasi
# ---------------------------------------------------------------------------
with tab_model:
    st.markdown(
        '<p class="section-title">Seberapa baik model ini</p>'
        '<p class="section-note">Dilatih dari 86.949 reservasi hotel setelah pembersihan data. '
        "Sebanyak 27% di antaranya dibatalkan.</p>",
        unsafe_allow_html=True,
    )
    path_hasil = MODELS / "hasil_perbandingan.csv"
    if path_hasil.exists():
        hasil_model = pd.read_csv(path_hasil)
        terbaik = hasil_model.sort_values("F1", ascending=False).iloc[0]
        m1, m2, m3 = st.columns(3)
        m1.metric("Model terbaik", str(terbaik["Model"]))
        m2.metric("Skor F1", f"{terbaik['F1']:.3f}")
        m3.metric("Recall", f"{terbaik['Recall']:.3f}")
        st.dataframe(hasil_model, hide_index=True)
    else:
        st.info("Tabel perbandingan belum ada. Jalankan notebooks/02_modeling.ipynb sampai selesai.")

    st.markdown(
        "**Cara membacanya.** Recall menunjukkan berapa persen booking yang akhirnya batal berhasil "
        "ditandai model. Bagi hotel, pembatalan yang terlewat biasanya lebih mahal daripada peringatan "
        "yang ternyata keliru. Precision menunjukkan berapa persen booking yang ditandai batal memang "
        "batal. F1 menggabungkan keduanya."
    )

    gambar_cm = MODELS / "confusion_matrix.png"
    gambar_fi = MODELS / "feature_importance.png"
    p1, p2 = st.columns(2, gap="large")
    if gambar_cm.exists():
        p1.image(str(gambar_cm), caption="Confusion matrix: tebakan benar dan salah pada data uji")
    if gambar_fi.exists():
        p2.image(str(gambar_fi), caption="Fitur yang paling memengaruhi prediksi")
