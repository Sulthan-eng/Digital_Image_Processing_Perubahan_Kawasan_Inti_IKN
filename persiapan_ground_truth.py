from pathlib import Path
import rasterio
from rasterio.mask import mask
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np

# =====================================================
# 1. PERSIAPAN LOKASI
# =====================================================

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
AOI_PATH = ROOT / "data" / "aoi_ikn.geojson"

OUTPUT = ROOT / "results" / "ground_truth"
OUTPUT.mkdir(parents=True, exist_ok=True)

if not AOI_PATH.exists():
    raise FileNotFoundError(f"AOI tidak ditemukan: {AOI_PATH}")

aoi = gpd.read_file(AOI_PATH)

if aoi.empty:
    raise ValueError("File AOI kosong.")

print("AOI berhasil dibaca")
print("CRS AOI:", aoi.crs)
print("Luas AOI (km2):", round(
    aoi.to_crs("EPSG:32750").area.sum() / 1_000_000, 2
))

# =====================================================
# 2. FUNGSI MENCARI BAND T50MMD
# =====================================================

def cari_band(tanggal, band, resolusi):
    safe_folders = [
        folder for folder in RAW.rglob("*.SAFE")
        if tanggal in folder.name and "T50MMD" in folder.name
    ]

    if not safe_folders:
        raise FileNotFoundError(
            f"Folder SAFE T50MMD untuk tanggal {tanggal} tidak ditemukan."
        )

    hasil = []

    for safe in safe_folders:
        for file in safe.rglob("*.jp2"):
            nama_file = file.name.upper()
            if f"_{band}_{resolusi.upper()}.JP2" in nama_file:
                hasil.append(file)

    if not hasil:
        raise FileNotFoundError(
            f"Band {band} {resolusi} untuk {tanggal} tidak ditemukan."
        )

    return hasil[0]


# =====================================================
# 3. MEMPROSES CITRA 2022 DAN 2026
# =====================================================

DATASET = {
    "2022": "20220226",
    "2026": "20260421"
}

BANDS = ["B02", "B03", "B04", "B08"]

for tahun, tanggal in DATASET.items():

    print(f"\nMemproses citra {tahun}...")

    band_data = {}
    profile = None

    for band in BANDS:

        path = cari_band(tanggal, band, "10m")

        with rasterio.open(path) as src:

            aoi_projected = aoi.to_crs(src.crs)

            hasil, transform = mask(
                src,
                aoi_projected.geometry,
                crop=True,
                nodata=0
            )

            band_data[band] = hasil[0]

            if profile is None:
                profile = src.profile.copy()

            print(f"{band} berhasil dipotong")

    # =================================================
    # 4. MENYIMPAN HASIL BAND
    # =================================================

    folder_output = OUTPUT / tahun
    folder_output.mkdir(exist_ok=True)

    for band, data in band_data.items():

        output_file = folder_output / f"{band}_10m.tif"

        output_profile = profile.copy()
        output_profile.update(
            driver="GTiff",
            height=data.shape[0],
            width=data.shape[1],
            count=1,
            dtype=data.dtype,
            transform=transform,
            compress="lzw"
        )

        with rasterio.open(
            output_file, "w", **output_profile
        ) as dst:
            dst.write(data, 1)

    # =================================================
    # 5. MEMBUAT KOMPOSIT TRUE COLOR
    # =================================================

    rgb = np.stack([
        band_data["B04"],
        band_data["B03"],
        band_data["B02"]
    ], axis=-1).astype("float32")

    valid = np.all(rgb > 0, axis=-1)

    if np.any(valid):
        batas = np.percentile(rgb[valid], [2, 98])
        rgb = np.clip(
            (rgb - batas[0]) / (batas[1] - batas[0]),
            0, 1
        )
    else:
        raise ValueError(f"Tidak ada piksel valid untuk {tahun}")

    rgb[~valid] = 0

    plt.figure(figsize=(10, 10))
    plt.imshow(rgb)
    plt.title(f"True Color Composite - {tahun}")
    plt.axis("off")

    plt.savefig(
        folder_output / f"true_color_{tahun}.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Hasil citra {tahun} berhasil disimpan.")

print("\nSEMUA PROSES SELESAI!")