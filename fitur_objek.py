# Fitur per objek (tahap 5): satu objek = satu komponen terhubung dari sebuah kelas.
# Kode kelas: 1 vegetasi, 2 terbuka, 3 terbangun, 4 air, 255 invalid.
# Konektivitas 8 tetangga, sama dengan notebook 02. Peta final sudah dibersihkan
# di notebook 02, jadi di sini tidak dibersihkan atau disaring lagi.

import numpy as np
import pandas as pd
from skimage.measure import label, regionprops


def bagi_aman(pembilang, penyebut):
    # sama dengan notebook 02: penyebut 0 menjadi NaN
    hasil = np.full(pembilang.shape, np.nan, dtype="float32")
    np.divide(pembilang, penyebut, out=hasil, where=(penyebut != 0))
    return hasil


def fitur_per_objek(peta_kelas, kelas_target, indeks=None, piksel_ha=0.01):
    mask = peta_kelas == kelas_target          # piksel 255 otomatis tidak ikut
    peta_label = label(mask, connectivity=2)   # connectivity=2 berarti 8 tetangga
    sisi_m = np.sqrt(piksel_ha * 10000)        # panjang sisi piksel (0,01 ha -> 10 m)

    # indeks boleh None, satu array, atau dictionary {nama: array}
    if indeks is None:
        indeks = {}
    elif not isinstance(indeks, dict):
        indeks = {"indeks": indeks}

    nama_kolom = ["id_objek", "jumlah_piksel", "luas_ha", "keliling_m", "kekompakan",
                  "eksentrisitas", "pusat_baris", "pusat_kolom"]
    for nama in indeks:
        nama_kolom.append("rerata_" + nama)

    hasil = []
    for objek in regionprops(peta_label):
        jumlah_piksel = int(objek.area)
        luas_m2 = jumlah_piksel * sisi_m ** 2
        # keliling dari regionprops adalah ESTIMASI: diukur lewat titik tengah
        # piksel tepi (persegi 10x10 piksel menjadi 360 m, bukan 400 m).
        # Tepi lubang di dalam objek ikut dihitung.
        keliling_m = objek.perimeter * sisi_m

        # kekompakan = 4*pi*luas/keliling^2 (luas m2, keliling m).
        # Nilainya TIDAK dipotong: objek kecil bisa lebih dari 1 karena kelilingnya estimasi.
        if keliling_m > 0:
            kekompakan = 4 * np.pi * luas_m2 / keliling_m ** 2
        else:
            kekompakan = np.nan                # objek 1 piksel: keliling 0

        pusat_baris, pusat_kolom = objek.centroid   # nomor piksel mulai dari 0
        baris = {
            "id_objek": objek.label,
            "jumlah_piksel": jumlah_piksel,
            "luas_ha": jumlah_piksel * piksel_ha,
            "keliling_m": keliling_m,
            "kekompakan": kekompakan,
            "eksentrisitas": objek.eccentricity,
            "pusat_baris": pusat_baris,
            "pusat_kolom": pusat_kolom,
        }
        # rerata tiap indeks di piksel objek, NaN diabaikan
        for nama, array in indeks.items():
            nilai = array[objek.coords[:, 0], objek.coords[:, 1]]
            baris["rerata_" + nama] = np.nanmean(nilai)
        hasil.append(baris)

    return pd.DataFrame(hasil, columns=nama_kolom)


if __name__ == "__main__":
    # Contoh pemakaian (jalankan dari folder utama repo): kelas 2 dan 3, tahun 2022 dan 2026
    for tahun in [2022, 2026]:
        peta = np.load(f"data/processed/kelas_{tahun}.npy")
        d = np.load(f"data/processed/clip_{tahun}.npz")
        merah, nir = d["REFL_B04"], d["REFL_B08"]
        # B11 20 m -> 10 m dengan nearest (tiap piksel jadi 2x2, titik asal grid sama)
        swir = np.repeat(np.repeat(d["REFL_B11"], 2, axis=0), 2, axis=1)[:nir.shape[0], :nir.shape[1]]
        # rumus dan pembatasan -1..1 sama dengan notebook 02
        indeks = {
            "ndvi": np.clip(bagi_aman(nir - merah, nir + merah), -1, 1),
            "ndbi": np.clip(bagi_aman(swir - nir, swir + nir), -1, 1),
        }
        tabel = [fitur_per_objek(peta, k, indeks).assign(kelas=nama) for k, nama in [(2, "terbuka"), (3, "terbangun")]]
        pd.concat(tabel).to_csv(f"results/fitur_objek_{tahun}.csv", index=False)
