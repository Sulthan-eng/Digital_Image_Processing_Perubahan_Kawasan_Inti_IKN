# AGENTS.md

Proyek Tugas Besar PCD: perubahan tutupan lahan kawasan inti IKN, 2022 vs 2026, citra Sentinel-2 L2A (tile T50MMD). Pembuatnya masih pemula dan harus bisa menjelaskan setiap baris kode saat tanya jawab. Detail proyek ada di `README.md`.

## Cara kerja
- Kerjakan bertahap. Jangan menulis atau mengubah banyak sel sekaligus.
- Jelaskan dulu rencananya dan tunggu persetujuan sebelum mengubah file.
- Jangan membuat branch, commit, push, atau PR kecuali diminta.
- Setelah menyarankan atau mengubah kode, jelaskan dengan bahasa Indonesia sederhana: apa yang berubah, kenapa metode atau parameter itu dipilih, dan apakah ada pelanggaran aturan di bawah.
- Jangan mengarang angka, hasil, atau sitasi. Angka hanya dari output sel yang sudah dijalankan. Referensi hanya yang sudah diverifikasi.

## Gaya kode
- Tulis di Jupyter Notebook (`.ipynb`), sederhana dan lurus. Tanpa class/OOP, tanpa folder `src/`, tanpa trik Python lanjutan.
- Komentar dan teks markdown berbahasa Indonesia. Pakai path relatif.
- Random seed `42`.
- Jangan terlalu overengineer dalam menulis kodingan, tulis kodingan dengan fungsi yang lazim dipakai di pengolahan citra digital (rasterio, numpy, scikit-image, OpenCV) yang memang biasanya dibuat oleh mahasiswa yang baru/sedang belajar terkait ini

## Aturan teknis PCD (wajib)
1. Analisis hanya memakai kanal asli `B02, B03, B04, B08, B11, SCL`. Reflektans = `(DN - 1000) / 10000`, DN=0 menjadi `NaN`. Dilarang memakai TCI/JPG/PNG untuk hitungan.
2. Samakan B11 dan SCL (20 m) ke grid 10 m. `SCL` wajib `nearest`.
3. 1 piksel 10 x 10 m = 0,01 ha.
4. Minimal 2 algoritma inti (mungkin: Otsu dan GLCM) ditulis manual dengan NumPy dari definisinya, lalu divalidasi dengan `scikit-image` atau OpenCV.
5. Bandingkan minimal 2 metode segmentasi secara kuantitatif pada AOI yang sama. Setiap parameter (ambang, kernel, level abu-abu) harus ada alasannya.
6. Gambar dan peta di `results/` wajib punya judul, legenda, skala/satuan, dan atribusi: `Contains modified Copernicus Sentinel data 2022, 2026` (cukup satu tahun bila hanya memuat satu tahun).

## Data dan Git
- `data/groundtruth_ikn.csv` adalah label manual. Jangan menimpa atau mengubah labelnya.
- Jangan commit `.SAFE`, `.jp2`, `.zip`, atau raster besar. `data/raw/` dan `data/processed/` tidak masuk Git.
- Jangan meninggalkan path lokal absolut (misalnya `C:\...`) di kode atau output notebook.
