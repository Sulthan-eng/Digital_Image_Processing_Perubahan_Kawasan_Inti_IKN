# Fungsi Otsu manual (NumPy) untuk mencari ambang pemisah dua kelompok.
# Dibuat agar dapat di-import oleh notebook 01 (EDA) dan notebook 02 (Sulthan).

import numpy as np

def otsu_manual(nilai, jumlah_bin=256):
    data = nilai[np.isfinite(nilai)].ravel()        # buang NaN (piksel tidak valid)
    jumlah, tepi = np.histogram(data, bins=jumlah_bin)
    tengah = (tepi[:-1] + tepi[1:]) / 2             # nilai tengah tiap bin
    skor_terbaik = -1
    ambang_terbaik = None
    for t in range(jumlah_bin - 1):
        if jumlah[t] == 0:   # bin kosong: pembagian sama, lewati
            continue
        n_kiri = jumlah[:t + 1].sum()
        n_kanan = jumlah[t + 1:].sum()
        rata_kiri = (jumlah[:t + 1] * tengah[:t + 1]).sum() / n_kiri
        rata_kanan = (jumlah[t + 1:] * tengah[t + 1:]).sum() / n_kanan
        skor = n_kiri * n_kanan * (rata_kiri - rata_kanan) ** 2
        if skor > skor_terbaik:
            skor_terbaik = skor
            ambang_terbaik = tengah[t]
    return ambang_terbaik
