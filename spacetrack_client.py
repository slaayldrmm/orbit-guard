import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://www.space-track.org"
LOGIN_URL = BASE_URL + "/ajaxauth/login"
RAW_DIR = Path("data/raw/spacetrack")
MIN_SECONDS_BETWEEN_REQUESTS = 5


class SpaceTrackClient:
    def __init__(self):
        try:
            self.user = os.environ["SPACETRACK_USER"]
            self.password = os.environ["SPACETRACK_PASSWORD"]
        except KeyError as exc:
            raise RuntimeError(
                f"Eksik ayar: {exc.args[0]}. .env dosyasını kontrol et."
            ) from exc
        self.session = requests.Session()
        self.last_request_time = 0.0

    def _wait(self):
        elapsed = time.time() - self.last_request_time
        if elapsed < MIN_SECONDS_BETWEEN_REQUESTS:
            time.sleep(MIN_SECONDS_BETWEEN_REQUESTS - elapsed)
        self.last_request_time = time.time()

    def login(self):
        self._wait()
        resp = self.session.post(
            LOGIN_URL,
            data={"identity": self.user, "password": self.password},
            timeout=60,
        )
        resp.raise_for_status()
        if "Failed" in resp.text:
            raise RuntimeError("Giriş başarısız: kullanıcı adı ya da şifre hatalı olabilir.")

    def gp_history(self, norad_id, limit):
        url = (
            f"{BASE_URL}/basicspacedata/query/class/gp_history"
            f"/NORAD_CAT_ID/{norad_id}/orderby/EPOCH%20desc/limit/{limit}/format/json"
        )
        self._wait()
        resp = self.session.get(url, timeout=120)
        resp.raise_for_status()
        return resp.json()

    def save_raw(self, records, norad_id):
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        path = RAW_DIR / f"gp_history_{norad_id}_{stamp}.json"
        path.write_text(json.dumps(records), encoding="utf-8")
        return path


if __name__ == "__main__":
    client = SpaceTrackClient()
    client.login()
    records = client.gp_history(25544, 3)
    if not records:
        raise RuntimeError("Sorgu boş döndü.")
    path = client.save_raw(records, 25544)
    print(f"Kayıt sayısı: {len(records)}")
    print(f"Dosya: {path}")
    print(f"Alanlar: {sorted(records[0].keys())}")
    for record in records:
        print(record.get("EPOCH"))

