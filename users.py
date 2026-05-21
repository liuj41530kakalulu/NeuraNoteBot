import json
import os
from datetime import date
from config import DATA_FILE, FREE_DAILY_LIMIT


def _load() -> dict:
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


def _save(data: dict):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_user(user_id: int) -> dict:
    data = _load()
    uid = str(user_id)
    if uid not in data:
        data[uid] = {
            "lang": "en",
            "is_pro": False,
            "daily_count": 0,
            "last_date": str(date.today()),
        }
        _save(data)
    return data[uid]


def set_lang(user_id: int, lang: str):
    data = _load()
    uid = str(user_id)
    if uid not in data:
        get_user(user_id)
        data = _load()
    data[uid]["lang"] = lang
    _save(data)


def can_analyze(user_id: int) -> bool:
    user = get_user(user_id)
    if user["is_pro"]:
        return True
    today = str(date.today())
    if user["last_date"] != today:
        return True
    return user["daily_count"] < FREE_DAILY_LIMIT


def set_pro(user_id: int):
    data = _load()
    uid = str(user_id)
    if uid not in data:
        get_user(user_id)
        data = _load()
    data[uid]["is_pro"] = True
    _save(data)


def record_analysis(user_id: int):
    data = _load()
    uid = str(user_id)
    today = str(date.today())
    if data[uid]["last_date"] != today:
        data[uid]["daily_count"] = 1
        data[uid]["last_date"] = today
    else:
        data[uid]["daily_count"] += 1
    _save(data)
