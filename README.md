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