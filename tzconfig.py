import os
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv

load_dotenv()


def get_timezone():
    name = os.environ.get("OBSERVER_TZ", "UTC")
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError as exc:
        raise RuntimeError(f"Geçersiz saat dilimi adı: {name}") from exc

