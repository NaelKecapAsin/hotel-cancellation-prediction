import base64
import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "models"

# Foto hero: taruh file di assets/hero.jpg (lihat panduan). Jika tidak ada,
# hero memakai ilustrasi fasad hotel sebagai cadangan.
FOTO_HERO = ROOT / "assets" / "hero.jpg"
# Isi kredit foto sesuai sumbernya, contoh: "Foto: Nama Fotografer di Unsplash"
FOTO_KREDIT = ""

st.set_page_config(
    page_title="Prediksi Pembatalan Booking Hotel",
    page_icon="🛎️",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Gaya visual
# Palet: laguna (hero), batu kapur (halaman), linen (kartu), kuningan (detail)
# Huruf: Bodoni Moda (judul dan angka), Pinyon Script (satu frasa di judul),
#        Figtree (teks)
# ---------------------------------------------------------------------------
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bodoni+Moda:opsz,wght@6..96,500;6..96,600&family=Figtree:wght@400;500;600&family=Pinyon+Script&display=swap');

:root {
  --lagoon: #14343A;
  --lagoon-2: #1F4A52;
  --page: #E8E5DC;
  --linen: #FBFAF6;
  --ink: #1C2A2D;
  --muted: #5E6B6D;
  --brass: #A98450;
  --brass-light: #E6C98F;
  --sage: #3E7A66;
  --amber: #B8862F;
  --risk: #9E3B38;
  --line: #D3CEC0;
  --serif: 'Bodoni Moda', Georgia, 'Times New Roman', serif;
  --script: 'Pinyon Script', 'Brush Script MT', cursive;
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

/* Hero berfoto */
.hero-wrap { position: relative; margin-bottom: 4rem; }
.hero2 {
  position: relative;
  min-height: 540px;
  border-radius: 6px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
  text-align: center;
  padding: 1.6rem 2rem 5.5rem;
  background: var(--lagoon);
  background-size: cover;
  background-position: center;
  color: #fff;
}
.hero2::before {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(20, 52, 58, 0.62) 0%, rgba(20, 52, 58, 0.38) 45%, rgba(20, 52, 58, 0.78) 100%);
}
.hero2 > * { position: relative; z-index: 1; }
.hero-brand {
  font-family: var(--serif);
  font-size: 1.15rem;
  letter-spacing: 0.02em;
  color: var(--linen);
  padding-bottom: 0.6rem;
  border-bottom: 1px solid rgba(230, 201, 143, 0.7);
}
.hero-body { max-width: 760px; padding-top: 2rem; }
.hero2 h1 {
  font-family: var(--serif);
  font-weight: 500;
  font-size: clamp(2.2rem, 5.2vw, 4rem);
  line-height: 1.08;
  letter-spacing: -0.01em;
  margin: 0 0 1.1rem;
  padding: 0 !important;
  color: #fff;
  text-shadow: 0 2px 24px rgba(0, 0, 0, 0.35);
}
.hero2 .script {
  display: block;
  font-family: var(--script);
  font-weight: 400;
  font-size: 1.3em;
  line-height: 1.15;
  letter-spacing: 0;
  color: var(--brass-light);
}
.hero2 p { color: #EAF0EE; font-size: 1.08rem; line-height: 1.6; max-width: 52ch; margin: 0 auto 0.9rem; }
.hero2 p.credit { font-size: 0.9rem; color: var(--brass-light); margin-bottom: 0; }
.hero-art { position: absolute !important; right: 2rem; bottom: 0; width: 200px; }
.hero-art svg { display: block; width: 100%; height: auto; }
.foto-kredit { position: absolute !important; right: 1rem; bottom: 0.6rem; font-size: 0.75rem; color: rgba(255, 255, 255, 0.75); }

/* Kotak info di tepi bawah hero */
.hero-bar {
  position: absolute;
  left: 50%;
  bottom: -2.4rem;
  transform: translateX(-50%);
  width: min(860px, 92%);
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  background: var(--linen);
  border: 1px solid var(--line);
  border-radius: 4px;
  box-shadow: 0 12px 32px rgba(20, 52, 58, 0.18);
}
.hero-bar .cell { padding: 1rem 1.2rem; text-align: left; }
.hero-bar .cell + .cell { border-left: 1px solid var(--line); }
.hero-bar .cell span { display: block; font-size: 0.82rem; color: var(--muted); margin-bottom: 0.2rem; }
.hero-bar .cell strong { font-family: var(--serif); font-size: 1.15rem; font-weight: 500; color: var(--ink); }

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

@media (max-width: 1000px) {
  .hero-art { display: none; }
}
@media (max-width: 760px) {
  .hero2 { min-height: 460px; padding: 1.2rem 1.2rem 4rem; }
  .hero-wrap { margin-bottom: 1.5rem; }
  .hero-bar {
    position: relative;
    left: auto;
    bottom: auto;
    transform: none;
    margin: -1.6rem auto 0;
    grid-template-columns: repeat(2, 1fr);
  }
  .hero-bar .cell:nth-child(odd) { border-left: 0; }
  .hero-bar .cell:nth-child(n+3) { border-top: 1px solid var(--line); }
}
@media (prefers-reduced-motion: reduce) {
  .meter i { animation: none; }
}
"""
st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)


@st.cache_data
def css_foto(versi_file):
    """Sematkan foto sebagai data URI supaya tidak butuh server gambar terpisah."""
    if not FOTO_HERO.exists():
        return ""
    data = base64.b64encode(FOTO_HERO.read_bytes()).decode()
    return ".hero2.foto{background-image:url(data:image/jpeg;base64," + data + ");}"


ADA_FOTO = FOTO_HERO.exists()
if ADA_FOTO:
    st.markdown(
        "<style>" + css_foto(FOTO_HERO.stat().st_mtime) + "</style>",
        unsafe_allow_html=True,
    )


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


def info_model():
    path = MODELS / "hasil_perbandingan.csv"
    if path.exists():
        h = pd.read_csv(path)
        t = h.sort_values("F1", ascending=False).iloc[0]
        return str(t["Model"]), f"{t['F1']:.3f}".replace(".", ",")
    return "-", "-"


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


def html_hero():
    nama_model, f1 = info_model()
    kelas = "hero2 foto" if ADA_FOTO else "hero2"
    seni = "" if ADA_FOTO else f'<div class="hero-art">{fasad_hotel()}</div>'
    kredit = f'<div class="foto-kredit">{FOTO_KREDIT}</div>' if ADA_FOTO and FOTO_KREDIT else ""
    sel = [
        ("Data latih", "86.949 reservasi"),
        ("Dibatalkan", "27% dari data"),
        ("Model terbaik", nama_model),
        ("Skor F1", f1),
    ]
    bar = "".join(f'<div class="cell"><span>{a}</span><strong>{b}</strong></div>' for a, b in sel)
    return (
        '<div class="hero-wrap">'
        f'<div class="{kelas}">{seni}'
        '<div class="hero-brand">Prediksi Pembatalan Hotel</div>'
        '<div class="hero-body">'
        '<h1>Booking mana yang akan <span class="script">benar-benar menginap?</span></h1>'
        "<p>Masukkan data satu reservasi. Model memperkirakan peluang pembatalannya, supaya tim front "
        "office tahu tamu mana yang perlu dihubungi lebih dulu.</p>"
        '<p class="credit">Tugas UAS Kecerdasan Buatan, Kelompok 10</p>'
        "</div>"
        f"{kredit}</div>"
        f'<div class="hero-bar">{bar}</div>'
        "</div>"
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
st.markdown(html_hero(), unsafe_allow_html=True)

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