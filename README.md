# Analisis Perubahan Tutupan Lahan Kawasan Inti IKN (2022–2026)

Repositori ini berisi pipeline pengolahan citra penginderaan jauh untuk mengukur transisi luas vegetasi, lahan terbuka, dan lahan terbangun di kawasan inti Ibu Kota Nusantara (IKN), Penajam Paser Utara, antara tahun 2022 dan 2026 menggunakan citra Sentinel-2 L2A.

**Stack:** Python (`NumPy`, `OpenCV`, `scikit-image`, `rasterio`)

**Nama Kelompok** :
- Alisya Duri Azizah (11241011)
- Kanjeng Ratu Atha (11241039)
- Sulthan Farizan Fawwaz (11241080)

## Setup Environment

1. Clone repositori dan masuk ke folder proyek:
   ```bash
   git clone https://github.com/Sulthan-eng/Digital_Image_Processing_Perubahan_Kawasan_Inti_IKN.git
   cd Digital_Image_Processing_Perubahan_Kawasan_Inti_IKN
   ```

2. Buat dan aktifkan virtual environment:
   ```bash
   python3 -m venv .venv
   # Linux/macOS:
   source .venv/bin/activate
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   ```

3. Instal seluruh dependensi:
   ```bash
   pip install -r requirements.txt
   ```
   *(Jalankan ulang perintah ini setiap kali melakukan `git pull` jika ada perubahan pada `requirements.txt`.)*

## Dataset & Atribusi

Data mentah Sentinel-2 L2A (`.SAFE`) berukuran >100 MB disimpan terpisah di Google Drive:
- **Link Dataset:** [Folder Dataset IKN (2022)](https://drive.google.com/drive/folders/1nETZbFDneAnmLIRzrpfcxVJ2p6QDMCSo?usp=sharing)
- **Link Dataset:** [Folder Dataset IKN (2026)](https://drive.google.com/drive/folders/1oPxy0PFqLALICpRQyLGc2JGNczdnX8Tm?usp=sharing)
- **Atribusi:** *Contains modified Copernicus Sentinel data 2022 & 2026*

Ekstrak folder `.SAFE` 2022 dan 2026 ke dalam `data/raw/` (otomatis diabaikan Git). Batas AOI sudah tersedia di `data/aoi_ikn.geojson`.

## Cara Menjalankan Pipeline

1. Pastikan `.venv` aktif dan data mentah sudah diletakkan di `data/raw/`.
2. Jalankan notebook secara berurutan:
   - `notebook/01_eda_eksplor.ipynb` — Cek metadata, clip AOI, dan eksplorasi dataset.
   - `notebook/02_preprocess_segmentasi.ipynb` — Prapemrosesan, *cloud masking*, NDVI/NDBI, dan segmentasi.
   - `notebook/03_fitur_matriks_evaluasi.ipynb` — Ekstraksi fitur GLCM, matriks transisi (ha), dan evaluasi.

## Reprodusibilitas
- **Python:** 3.12
- **Random Seed:** `42`
- **Versi Pustaka:** Terdokumentasi di `requirements.txt` (akan dikunci sebelum pengumpulan akhir).