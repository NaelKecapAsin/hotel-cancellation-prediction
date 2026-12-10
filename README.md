# Prediksi Pembatalan Booking Hotel

Proyek UAS mata kuliah Kecerdasan Buatan (Team-Based Project) oleh **Kelompok 10**.
Dosen pengampu: Nughthoh Arfawi Kurdhi, S.Si., M.Si., Ph.D.

Model machine learning ini memprediksi apakah sebuah booking hotel akan **dibatalkan** atau tidak.
Topik ini mengangkat penerapan AI di bidang *hospitality*, khususnya manajemen pendapatan dan
efisiensi operasional hotel.

## Latar Belakang
Pembatalan booking membuat kamar kosong dan pendapatan hotel tidak pasti. Jika hotel tahu booking
mana yang berisiko batal, hotel dapat:
- mengatur strategi overbooking dan harga (dynamic pricing),
- menghubungi tamu berisiko tinggi lebih awal untuk konfirmasi ulang,
- merencanakan staf dan operasional dengan lebih tepat.

Model ini hanya menandai risiko. Keputusan akhir tetap di tangan staf hotel, karena model tidak
memahami alasan pribadi tamu (misalnya sakit atau bencana alam).

## Dataset
- Sumber: [Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (Kaggle)
- Isi: 119.390 booking dari dua hotel (City Hotel dan Resort Hotel), 32 kolom
- Target: `is_canceled` (0 = tidak batal, 1 = batal)
- File di repo: `data/hotel_bookings.csv` (asli) dan `data/hotel_bookings_clean.csv` (hasil pembersihan)

## Struktur Repositori
```
hotel-cancellation-prediction/
├── data/
│   ├── hotel_bookings.csv
│   └── hotel_bookings_clean.csv
├── notebooks/
│   ├── 01_eda_cleaning.ipynb
│   └── 02_modeling.ipynb
├── src/
│   └── app.py
├── models/
│   ├── model.joblib
│   ├── defaults.json
│   ├── hasil_perbandingan.csv
│   ├── confusion_matrix.png
│   └── feature_importance.png
├── requirements.txt
└── README.md
```

## Pembersihan Data
Detail kode ada di `notebooks/01_eda_cleaning.ipynb`.

| Temuan | Tindakan | Alasan |
|---|---|---|
| `reservation_status` dan `reservation_status_date` | Dibuang | *Data leakage*: kolom ini sudah berisi jawaban akhir booking |
| `company` (112.593 kosong, sekitar 94%) | Dibuang | Hampir seluruhnya kosong |
| `agent` (16.340 kosong, ID terlalu banyak) | Diganti kolom `has_agent` (0/1) | Cukup mencatat ada atau tidaknya agen |
| `children` (4 kosong), `country` (488 kosong) | Diisi 0 dan "Unknown" | Jumlah kecil, tidak perlu menghapus baris |
| Baris duplikat | Dihapus | Mencegah model menghafal baris yang sama |
| Booking tanpa tamu, `adr` negatif atau di atas 5000 (168 baris) | Dihapus | Data tidak valid |

Hasil: **119.390 menjadi 86.949 baris**, 29 kolom (28 fitur dan 1 target).
Proporsi pembatalan bergeser dari 37,0% menjadi 27,3%, karena banyak duplikat berasal dari booking
yang tidak dibatalkan.

## Metode
- Pembagian data: 80% latih dan 20% uji (`random_state=42`, `stratify` pada target)
- Preprocessing: `StandardScaler` untuk kolom angka, `OneHotEncoder` untuk kolom kategori,
  digabung dengan model dalam satu `Pipeline`
- Tiga model dibandingkan: Logistic Regression, Decision Tree (`max_depth=15`), dan
  Random Forest (`n_estimators=100`, `max_depth=20`)
- Model terbaik dipilih berdasarkan skor F1 dan disimpan ke `models/model.joblib`

## Hasil
Perbandingan pada data uji (17.390 baris):

| Model | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|
| Logistic Regression | [ISI] | [ISI] | [ISI] | [ISI] |
| Decision Tree | [ISI] | [ISI] | [ISI] | [ISI] |
| Random Forest | [ISI] | [ISI] | [ISI] | [ISI] |

**Model terbaik: [ISI: nama model]** dengan F1 sebesar [ISI].

[ISI: 2-3 kalimat analisis. Contoh: apakah recall cukup tinggi? Bagi hotel, booking batal yang
terlewat biasanya lebih merugikan daripada alarm palsu.]

### Confusion Matrix
![Confusion Matrix](models/confusion_matrix.png)

### Fitur Paling Berpengaruh
![Feature Importance](models/feature_importance.png)

[ISI: sebutkan 3-5 fitur teratas dari gambar, dan jelaskan satu kalimat mengapa masuk akal.]

## Cara Menjalankan
Versi yang dipakai: Python [ISI: hasil `python --version`].

1. Clone repositori:
   ```bash
   git clone https://github.com/NaelKecapAsin/hotel-cancellation-prediction.git
   cd hotel-cancellation-prediction
   ```
2. Pasang library:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Jalankan aplikasi demo:
   ```bash
   python -m streamlit run src/app.py
   ```
4. Buka `http://localhost:8501`, isi data booking, lalu klik **Prediksi**.

Untuk mengulang pembersihan dan pelatihan, jalankan `notebooks/01_eda_cleaning.ipynb` lalu
`notebooks/02_modeling.ipynb` dengan **Run All**.

### Contoh Penggunaan
| Skenario | Input | Hasil |
|---|---|---|
| A | Lead time 300, deposit `Non Refund`, segmen `Groups` |  100% Peluang Dibatalkan |
| B | Lead time 5, deposit `No Deposit`, 2 permintaan khusus | 0% Peluang dibatalkan |

## Keterbatasan
- Data berasal dari dua hotel di Portugal, sehingga belum tentu cocok untuk hotel di Indonesia.
- Model memakai data historis dan tidak bisa memprediksi kejadian luar biasa.
- Aplikasi demo mengisi sebagian kolom dengan nilai tipikal (median atau modus), jadi hasilnya
  berupa perkiraan.
- Model hanya menandai risiko, keputusan akhir tetap pada manusia.

## Anggota dan Kontribusi
| Nama | NIM | Kontribusi |
|---|---|---|
| Adrian Nathanael Dewanto | 21108052610003 | [ISI] |
| Aisya Rizqi Pradania | 21108052610005 | [ISI] |
| Aliyya Arvita Ramadhani | 21108052610010 | [ISI] |

## Alur Kolaborasi
Pekerjaan dibagi ke branch `feature/data-cleaning`, `feature/modeling`, `feature/demo-app`, dan
`feature/readme`, lalu digabung ke `main` lewat pull request.
