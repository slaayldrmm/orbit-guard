import time
from datetime import datetime, timezone
from pathlib import Path

import requests

URL = "https://celestrak.org/NORAD/elements/gp.php?GROUP=active&FORMAT=tle"
RAW_DIR = Path("data/raw")
MAX_AGE_SECONDS = 2 * 60 * 60


def latest_raw_file():
    files = sorted(RAW_DIR.glob("active_*.tle"))
    return files[-1] if files else None


def is_fresh(path):
    return (time.time() - path.stat().st_mtime) < MAX_AGE_SECONDS


def download_tles():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    resp = requests.get(URL, timeout=60)
    resp.raise_for_status()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = RAW_DIR / f"active_{stamp}.tle"
    path.write_text(resp.text, encoding="utf-8")
    return path


def get_tles():
    latest = latest_raw_file()
    if latest is not None and is_fresh(latest):
        return latest
    return download_tles()


def parse_tles(path):
    text = path.read_text(encoding="utf-8")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    records = []
    for i in range(0, len(lines) - 2, 3):
        name, l1, l2 = lines[i], lines[i + 1], lines[i + 2]
        if not (l1.startswith("1 ") and l2.startswith("2 ")):
            continue
        records.append(
            {"name": name, "norad_id": int(l1[2:7]), "line1": l1, "line2": l2}
        )
    return records


if __name__ == "__main__":
    path = get_tles()
    records = parse_tles(path)
    print(f"Dosya: {path}")
    print(f"Uydu sayısı: {len(records)}")
    print(records[0])
