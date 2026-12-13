from pathlib import Path

from build_table import build_table
from fetch_tles import get_tles, parse_tles
from validate import validate_table

PROCESSED_DIR = Path("data/processed")
REJECTED_DIR = Path("data/rejected")


def run():
    raw_path = get_tles()
    records = parse_tles(raw_path)
    df, skipped = build_table(records)
    df = df.drop_duplicates(subset=["norad_id", "epoch"])
    clean, rejected, report = validate_table(df)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REJECTED_DIR.mkdir(parents=True, exist_ok=True)
    clean_path = PROCESSED_DIR / (raw_path.stem + ".parquet")
    rejected_path = REJECTED_DIR / (raw_path.stem + ".parquet")
    clean.to_parquet(clean_path, index=False)
    rejected.to_parquet(rejected_path, index=False)

    print(f"Ham kayıt: {len(records)}")
    print(f"Ayrıştırma sırasında atlanan: {skipped}")
    print(f"Doğrulamaya giren satır: {len(df)}")
    print(f"Temiz satır: {len(clean)}")
    print(f"Reddedilen satır: {len(rejected)}")
    print("Kontrol bazında kalan sayısı:")
    for name, count in report.items():
        print(f"  {name}: {count}")
    print(f"Temiz dosya: {clean_path}")
    print(f"Reddedilen dosya: {rejected_path}")


if __name__ == "__main__":
    run()

