import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Observer:
    lat_deg: float
    lon_deg: float
    alt_m: float


def get_observer():
    try:
        return Observer(
            lat_deg=float(os.environ["OBSERVER_LAT"]),
            lon_deg=float(os.environ["OBSERVER_LON"]),
            alt_m=float(os.environ.get("OBSERVER_ALT_M", "0")),
        )
    except KeyError as exc:
        raise RuntimeError(
            f"Eksik ayar: {exc.args[0]}. .env dosyasını kontrol et."
        ) from exc

