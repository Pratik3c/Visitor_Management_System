from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

try:
    IST = ZoneInfo("Asia/Kolkata")
except Exception:
    # Fallback for environments (e.g., Windows without tzdata): fixed UTC+05:30 offset
    IST = timezone(timedelta(hours=5, minutes=30))


def ist_now() -> datetime:
    """Return timezone-aware IST datetime."""
    return datetime.now(IST)


def ist_today():
    """Return today's date in IST."""
    return ist_now().date()