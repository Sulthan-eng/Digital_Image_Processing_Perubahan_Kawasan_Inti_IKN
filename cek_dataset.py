
from pathlib import Path

# Lokasi folder proyek
PROJECT_DIR = Path(__file__).resolve().parent
RAW_DIR = PROJECT_DIR / "data" / "raw"

# Band yang dibutuhkan
BANDS = {
    "B02": "Blue",
    "B03": "Green",
    "B04": "Red",
    "B08": "Near Infrared",
    "B11": "SWIR",
    "SCL": "Scene Classification",
}

YEARS = {
    "2022": "20220226",
    "2026": "20260421",
}

print("=" * 65)
print("PEMERIKSAAN DATASET SENTINEL-2")
print("=" * 65)

if not RAW_DIR.exists():
    raise FileNotFoundError(
        f"Folder raw tidak ditemukan: {RAW_DIR}"
    )

for year, date_code in YEARS.items():
    print(f"\nDATA CITRA TAHUN {year}")
    print("-" * 65)

    safe_folders = [
        folder for folder in RAW_DIR.glob("*.SAFE")
        if date_code in folder.name
    ]

    if not safe_folders:
        print("Folder SAFE tidak ditemukan.")
        continue

    # Cari file pada seluruh folder SAFE dengan tanggal tersebut
    found_files = {}

    for safe in safe_folders:
        for file in safe.rglob("*.jp2"):
            for band in BANDS:
                if f"_{band}_" in file.name:
                    found_files.setdefault(band, []).append(file)

    for band, description in BANDS.items():
        files = found_files.get(band, [])

        if files:
            print(f"[ADA]       {band} - {description}")
            for file in files:
                print(f"            {file.relative_to(RAW_DIR)}")
        else:
            print(f"[BELUM ADA] {band} - {description}")

print("\n" + "=" * 65)
print("PEMERIKSAAN SELESAI")
print("=" * 65)
