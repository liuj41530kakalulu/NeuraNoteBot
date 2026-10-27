from datetime import date, datetime, timedelta, timezone
from pymongo import MongoClient
from config import MONGODB_URI, FREE_DAILY_LIMIT, SESSION_TTL_SECONDS, PRO_PERIOD_DAYS

_client = MongoClient(MONGODB_URI)
_db = _client["neuranote"]
_col = _db["users"]
_sessions = _db["sessions"]

# Extracted PDF text is kept only temporarily; MongoDB deletes it automatically
# SESSION_TTL_SECONDS after the last upload (TTL index on `updated_at`).
_sessions.create_index("updated_at", expireAfterSeconds=SESSION_TTL_SECONDS)


def get_user(user_id: int) -> dict:
    uid = str(user_id)
    user = _col.find_one({"_id": uid})
    if not user:
        user = {
            "_id": uid,
            "lang": "en",
            "is_pro": False,
            "daily_count": 0,
            "last_date": str(date.today()),
        }
        _col.insert_one(user)
    elif user.get("is_pro") and not user.get("pro_until"):
        # Migration: legacy permanent Pro -> 30 days from first access after upgrade
        until = datetime.now(timezone.utc) + timedelta(days=PRO_PERIOD_DAYS)
        _col.update_one({"_id": uid}, {"$set": {"pro_until": until}})
        user["pro_until"] = until
    return user


def _aware(dt):
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def pro_until(user_id: int):
    """Pro expiry (UTC datetime) or None if never subscribed."""
    return _aware(get_user(user_id).get("pro_until"))


def is_pro(user_id: int) -> bool:
    until = pro_until(user_id)
    return until is not None and until > datetime.now(timezone.utc)


def pro_expired(user_id: int) -> bool:
    """True if the user had Pro before but it has expired."""
    until = pro_until(user_id)
    return until is not None and until <= datetime.now(timezone.utc)


def set_lang(user_id: int, lang: str):
    _col.update_one({"_id": str(user_id)}, {"$set": {"lang": lang}}, upsert=True)


def extend_pro(user_id: int, days: int = PRO_PERIOD_DAYS) -> datetime:
    """Add `days` of Pro, stacking on the current expiry if still active."""
    now = datetime.now(timezone.utc)
    current = pro_until(user_id)
    start = current if current and current > now else now
    until = start + timedelta(days=days)
    _col.update_one(
        {"_id": str(user_id)},
        {"$set": {"is_pro": True, "pro_until": until}},
        upsert=True,
    )
    return until


def remaining_today(user_id: int) -> int:
    user = get_user(user_id)
    used = user["daily_count"] if user["last_date"] == str(date.today()) else 0
    return max(0, FREE_DAILY_LIMIT - used)


def can_analyze(user_id: int) -> bool:
    if is_pro(user_id):
        return True
    return remaining_today(user_id) > 0


def record_analysis(user_id: int):
    today = str(date.today())
    user = get_user(user_id)
    if user["last_date"] != today:
        _col.update_one(
            {"_id": str(user_id)},
            {"$set": {"daily_count": 1, "last_date": today}},
        )
    else:
        _col.update_one(
            {"_id": str(user_id)},
            {"$inc": {"daily_count": 1}},
        )


# ── PDF session storage (survives restarts / redeploys, auto-expires) ────────

def save_session(user_id: int, text: str):
    _sessions.update_one(
        {"_id": str(user_id)},
        {"$set": {"text": text, "updated_at": datetime.now(timezone.utc)}},
        upsert=True,
    )


def get_session(user_id: int) -> str | None:
    doc = _sessions.find_one({"_id": str(user_id)})
    return doc["text"] if doc else None
