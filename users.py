from datetime import date
from pymongo import MongoClient
from config import MONGODB_URI, FREE_DAILY_LIMIT

_client = MongoClient(MONGODB_URI)
_col = _client["neuranote"]["users"]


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
    return user


def set_lang(user_id: int, lang: str):
    _col.update_one({"_id": str(user_id)}, {"$set": {"lang": lang}}, upsert=True)


def set_pro(user_id: int):
    _col.update_one({"_id": str(user_id)}, {"$set": {"is_pro": True}}, upsert=True)


def can_analyze(user_id: int) -> bool:
    user = get_user(user_id)
    if user["is_pro"]:
        return True
    today = str(date.today())
    if user["last_date"] != today:
        return True
    return user["daily_count"] < FREE_DAILY_LIMIT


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
