# Fitur per objek (tahap 5): satu objek = satu komponen terhubung dari sebuah kelas.
# Kode kelas: 1 vegetasi, 2 terbuka, 3 terbangun, 4 air, 255 invalid.
#
# Pelabelan, id objek, dan batas luas minimum SAMA dengan notebook 03 (tabel
# results/fitur_objek_peta_kelas.csv). Luas, keliling, dan kekompakan resmi ada di
# tabel itu, jadi di sini tidak dihitung ulang (luas_ha hanya untuk pengecekan).
# File ini hanya menambah eksentrisitas, rerata NDVI, NDBI, dan MNDWI.
#
# KUNCI GABUNG kedua tabel: ["tahun", "kelas", "id_objek"].
# id_objek saja TIDAK cukup, karena nomornya berulang di tiap tahun dan kelas.

import json
import sys

import cv2
import numpy as np
import pandas as pd
from affine import Affine
from rasterio.warp import Resampling, reproject
from skimage.measure import regionprops

NAMA_KELAS = {2: "terbuka", 3: "terbangun"}
KUNCI = ["tahun", "kelas", "id_objek"]
LUAS_MIN_PIKSEL = 100    # 100 piksel = 1 ha
HA_PER_PIKSEL = 0.01     # 1 piksel 10 m x 10 m = 0,01 ha


def ambil_objek(peta_kelas, kode):
    # sama dengan notebook 03: 8 tetangga, label 0 adalah latar
    biner = (peta_kelas == kode).astype(np.uint8)   # piksel 255 otomatis tidak ikut
    jumlah, label, statistik, _ = cv2.connectedComponentsWithStats(biner, connectivity=8)
    return jumlah - 1, label, statistik


def bagi_aman(pembilang, penyebut):
    # sama dengan notebook 02: penyebut 0 menjadi NaN
    hasil = np.full(pembilang.shape, np.nan, dtype="float32")
    np.divide(pembilang, penyebut, out=hasil, where=(penyebut != 0))
    return hasil


def b11_ke_10m(b11, ukuran_10m):
    # nearest: tiap piksel 20 m menjadi 2x2 piksel 10 m (titik asal kedua grid sama),
    # lalu dipotong sesuai ukuran 10 m
    besar = np.repeat(np.repeat(b11, 2, axis=0), 2, axis=1)
    return besar[:ukuran_10m[0], :ukuran_10m[1]]


def hitung_indeks(tahun):
    # dijalankan dari folder utama repo
    d = np.load(f"data/processed/clip_{tahun}.npz")
    hijau, merah, nir = d["REFL_B03"], d["REFL_B04"], d["REFL_B08"]
    swir = b11_ke_10m(d["REFL_B11"], nir.shape)
    indeks = {
        "ndvi": bagi_aman(nir - merah, nir + merah),
        "ndbi": bagi_aman(swir - nir, swir + nir),
        "mndwi": bagi_aman(hijau - swir, hijau + swir),
    }
    # Dibatasi -1..1 seperti notebook 02. np.clip membuat SALINAN baru,
    # jadi data reflektans asli di file tidak berubah.
    for nama in indeks:
        indeks[nama] = np.clip(indeks[nama], -1.0, 1.0)
    return indeks


def fitur_per_objek(peta_kelas, kelas_target, tahun, indeks):
    # indeks: dictionary {nama: array 10 m}, misalnya hasil hitung_indeks(tahun)
    jumlah, label, statistik = ambil_objek(peta_kelas, kelas_target)

    nama_kolom = KUNCI + ["jumlah_piksel", "luas_ha", "eksentrisitas"]
    for nama in indeks:
        nama_kolom.append("rerata_" + nama)

    hasil = []
    # regionprops memakai citra label dari cv2, jadi objek.label = id_objek
    for objek in regionprops(label):
        jumlah_piksel = int(objek.area)
        # disaring SESUDAH penomoran, jadi id boleh melompat (sama dengan notebook 03)
        if jumlah_piksel < LUAS_MIN_PIKSEL:
            continue

        baris = {
            "tahun": tahun,
            "kelas": NAMA_KELAS[kelas_target],
            "id_objek": objek.label,
            "jumlah_piksel": jumlah_piksel,
            "luas_ha": jumlah_piksel * HA_PER_PIKSEL,
            "eksentrisitas": objek.eccentricity,
        }
        # rerata tiap indeks di piksel objek, NaN diabaikan
        for nama, array in indeks.items():
            nilai = array[objek.coords[:, 0], objek.coords[:, 1]]
            baris["rerata_" + nama] = np.nanmean(nilai)
        hasil.append(baris)

    return pd.DataFrame(hasil, columns=nama_kolom)


def cek_b11(tahun):
    # bukti: b11_ke_10m sama dengan reproject nearest yang dipakai notebook 02
    d = np.load(f"data/processed/clip_{tahun}.npz")
    with open(f"data/processed/clip_{tahun}_meta.json") as berkas:
        meta = json.load(berkas)
    ukuran = d["REFL_B04"].shape
    acuan = np.full(ukuran, np.nan, dtype="float32")
    reproject(
        source=d["REFL_B11"],
        destination=acuan,
        src_transform=Affine(*meta["transform_20m"]), src_crs=meta["crs"],
        dst_transform=Affine(*meta["transform_10m"]), dst_crs=meta["crs"],
        src_nodata=np.nan, dst_nodata=np.nan,
        resampling=Resampling.nearest,
    )
    assert np.array_equal(b11_ke_10m(d["REFL_B11"], ukuran), acuan, equal_nan=True), f"B11 {tahun} beda"
    print(f"{tahun}: B11 10 m sama dengan reproject nearest")


def cek_tabel_atha(tabel, atha, peta_kelas, kelas_target, tahun):
    # bandingkan satu kelompok (tahun, kelas) dengan tabel notebook 03
    nama = NAMA_KELAS[kelas_target]
    acuan = atha[(atha["tahun"] == tahun) & (atha["kelas"] == nama)].reset_index(drop=True)

    beda_id = set(tabel["id_objek"]) ^ set(acuan["id_objek"])
    assert len(tabel) == len(acuan) and not beda_id, (
        f"{tahun} {nama}: jumlah {len(tabel)} vs {len(acuan)}, id berbeda {sorted(beda_id)[:10]}")

    gabung = tabel.merge(acuan, on=KUNCI, suffixes=("", "_atha"), validate="one_to_one")
    beda_luas = gabung[~np.isclose(gabung["luas_ha"], gabung["luas_ha_atha"])]
    assert beda_luas.empty, f"{tahun} {nama}: luas_ha berbeda\n{beda_luas[KUNCI + ['luas_ha', 'luas_ha_atha']]}"

    # pusat versi notebook 03 = tengah kotak pembatas. Hanya untuk pengecekan,
    # tidak disimpan ke CSV supaya kolomnya tidak ganda saat digabung.
    _, _, statistik = ambil_objek(peta_kelas, kelas_target)
    x, y, lebar, tinggi, _ = statistik[acuan["id_objek"].to_numpy()].T
    assert np.array_equal(y + tinggi // 2, acuan["pusat_baris"]), f"{tahun} {nama}: pusat_baris berbeda"
    assert np.array_equal(x + lebar // 2, acuan["pusat_kolom"]), f"{tahun} {nama}: pusat_kolom berbeda"

    print(f"{tahun} {nama}: {len(tabel)} objek, id, luas_ha, dan pusat sama dengan tabel notebook 03")


if __name__ == "__main__":
    # Jalankan dari folder utama repo. Lokasi tabel notebook 03 bisa diganti lewat argumen.
    berkas_atha = sys.argv[1] if len(sys.argv) > 1 else "results/fitur_objek_peta_kelas.csv"
    atha = pd.read_csv(berkas_atha)

    semua = []
    for tahun in [2022, 2026]:
        cek_b11(tahun)
        peta = np.load(f"data/processed/kelas_{tahun}.npy")
        indeks = hitung_indeks(tahun)
        tabel_tahun = []
        for kelas in NAMA_KELAS:
            tabel = fitur_per_objek(peta, kelas, tahun, indeks)
            cek_tabel_atha(tabel, atha, peta, kelas, tahun)
            tabel_tahun.append(tabel)
        tabel_tahun = pd.concat(tabel_tahun, ignore_index=True)
        tabel_tahun.to_csv(f"results/fitur_objek_{tahun}.csv", index=False)
        semua.append(tabel_tahun)

    # uji gabung: semua baris harus berpasangan satu lawan satu
    semua = pd.concat(semua, ignore_index=True)
    gabung = atha.merge(semua, on=KUNCI, how="outer", validate="one_to_one",
                        indicator=True, suffixes=("", "_cek"))
    assert (gabung["_merge"] == "both").all(), gabung["_merge"].value_counts()
    assert len(gabung) == len(atha) == len(semua)
    print(f"Gabung dengan tabel notebook 03: {len(gabung)} baris, satu lawan satu")
