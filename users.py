import re
from datetime import date, datetime, timedelta, timezone
from pymongo import MongoClient, ReturnDocument
from config import (
    MONGODB_URI,
    FREE_DAILY_LIMIT,
    FIRST_DAY_FREE_LIMIT,
    SESSION_TTL_SECONDS,
    PRO_PERIOD_DAYS,
    REFERRAL_REWARD_DAYS,
    REFERRAL_MAX_REWARDS,
)

_client = MongoClient(MONGODB_URI)
_db = _client["neuranote"]
_col = _db["users"]
_sessions = _db["sessions"]
_payments = _db["payments"]

_PAYLOAD_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def use_database(db) -> None:
    """Point the module at another database (used by tests)."""
    global _db, _col, _sessions, _payments
    _db = db
    _col = db["users"]
    _sessions = db["sessions"]
    _payments = db["payments"]


def init_indexes() -> None:
    """Create indexes. Called once at startup (not at import, so imports never block)."""
    # Extracted PDF text is kept only temporarily; MongoDB deletes it automatically
    # SESSION_TTL_SECONDS after the last upload (TTL index on `updated_at`).
    _sessions.create_index("updated_at", expireAfterSeconds=SESSION_TTL_SECONDS)
    _col.create_index("source")
    _col.create_index("referred_by")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _today() -> str:
    return str(date.today())


# ── Start payload: ?start=<source> or ?start=ref_<user_id> ───────────────────

def parse_start_payload(payload: str | None) -> tuple[str | None, int | None]:
    """Return (source, referrer_id) from a /start deep-link payload.

    `ref_123` -> ("ref", 123); `v2ex` -> ("v2ex", None); invalid -> (None, None).
    """
    if not payload or not _PAYLOAD_RE.match(payload):
        return None, None
    if payload.startswith("ref_"):
        rest = payload[4:]
        if rest.isdigit():
            return "ref", int(rest)
        return None, None
    return payload.lower(), None


def lang_from_telegram(language_code: str | None) -> str:
    code = (language_code or "").lower()
    if code.startswith("zh"):
        return "cn"
    if code.startswith("ja"):
        return "jp"
    return "en"


def register_user(user_id: int, payload: str | None = None,
                  language_code: str | None = None) -> tuple[dict, bool]:
    """Create the user on first /start, recording source + referrer (first touch).

    Returns (user, created). Existing users are never re-attributed.
    """
    uid = str(user_id)
    existing = _col.find_one({"_id": uid})
    if existing:
        return get_user(user_id), False

    source, referrer = parse_start_payload(payload)
    if referrer is not None and (referrer == user_id or not _col.find_one({"_id": str(referrer)})):
        referrer = None  # self-referral or unknown inviter
        source = "ref_invalid" if source == "ref" else source
    doc = _new_user_doc(uid, lang_from_telegram(language_code))
    doc["source"] = source or "direct"
    if referrer is not None:
        doc["referred_by"] = str(referrer)
    _col.update_one({"_id": uid}, {"$setOnInsert": doc}, upsert=True)
    return _col.find_one({"_id": uid}), True


def _new_user_doc(uid: str, lang: str = "en") -> dict:
    today = _today()
    return {
        "_id": uid,
        "lang": lang,
        "is_pro": False,
        "daily_count": 0,
        "last_date": today,
        "first_date": today,
        "created_at": _now(),
        "analyses_total": 0,
    }


def get_user(user_id: int) -> dict:
    uid = str(user_id)
    user = _col.find_one({"_id": uid})
    if not user:
        user = _new_user_doc(uid)
        user["source"] = "direct"
        _col.update_one({"_id": uid}, {"$setOnInsert": user}, upsert=True)
        user = _col.find_one({"_id": uid})
    elif user.get("is_pro") and not user.get("pro_until"):
        # Migration: legacy permanent Pro -> 30 days from first access after upgrade
        until = _now() + timedelta(days=PRO_PERIOD_DAYS)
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
    return until is not None and until > _now()


def pro_expired(user_id: int) -> bool:
    """True if the user had Pro before but it has expired."""
    until = pro_until(user_id)
    return until is not None and until <= _now()


def set_lang(user_id: int, lang: str):
    _col.update_one({"_id": str(user_id)}, {"$set": {"lang": lang}}, upsert=True)


def extend_pro(user_id: int, days: int = PRO_PERIOD_DAYS) -> datetime:
    """Add `days` of Pro, stacking on the current expiry if still active."""
    now = _now()
    current = pro_until(user_id)
    start = current if current and current > now else now
    until = start + timedelta(days=days)
    _col.update_one(
        {"_id": str(user_id)},
        {"$set": {"is_pro": True, "pro_until": until}},
        upsert=True,
    )
    return until


# ── Free quota ───────────────────────────────────────────────────────────────

def daily_limit(user_id: int) -> int:
    """Free PDFs allowed today: FIRST_DAY_FREE_LIMIT on the signup day, else FREE_DAILY_LIMIT."""
    user = get_user(user_id)
    if user.get("first_date") == _today():
        return max(FIRST_DAY_FREE_LIMIT, FREE_DAILY_LIMIT)
    return FREE_DAILY_LIMIT


def is_first_day(user_id: int) -> bool:
    return get_user(user_id).get("first_date") == _today()


def remaining_today(user_id: int) -> int:
    user = get_user(user_id)
    used = user["daily_count"] if user["last_date"] == _today() else 0
    return max(0, daily_limit(user_id) - used)


def can_analyze(user_id: int) -> bool:
    if is_pro(user_id):
        return True
    return remaining_today(user_id) > 0


def record_analysis(user_id: int):
    today = _today()
    user = get_user(user_id)
    now = _now()
    update: dict = {"$inc": {"analyses_total": 1}, "$set": {"last_analysis_at": now}}
    if user["last_date"] != today:
        update["$set"].update({"daily_count": 1, "last_date": today})
    else:
        update["$inc"]["daily_count"] = 1
    if not user.get("first_analysis_at"):
        update["$set"]["first_analysis_at"] = now
    _col.update_one({"_id": str(user_id)}, update)


# ── Referrals ────────────────────────────────────────────────────────────────

def maybe_reward_referral(user_id: int) -> tuple[bool, int | None]:
    """Grant the referral reward once, after the invitee's first analysis.

    Returns (invitee_rewarded, inviter_id_if_rewarded).
    """
    uid = str(user_id)
    # Atomically claim the reward so it can only ever be granted once.
    invitee = _col.find_one_and_update(
        {
            "_id": uid,
            "referred_by": {"$exists": True},
            "referral_rewarded": {"$ne": True},
            "analyses_total": {"$gte": 1},
        },
        {"$set": {"referral_rewarded": True}},
        return_document=ReturnDocument.AFTER,
    )
    if not invitee:
        return False, None
    inviter_id = invitee["referred_by"]
    inviter = _col.find_one_and_update(
        {"_id": inviter_id, "referral_rewards": {"$not": {"$gte": REFERRAL_MAX_REWARDS}}},
        {"$inc": {"referral_rewards": 1}},
        return_document=ReturnDocument.AFTER,
    )
    extend_pro(user_id, REFERRAL_REWARD_DAYS)
    if not inviter:
        return True, None  # inviter hit the cap: invitee still gets their bonus
    extend_pro(int(inviter_id), REFERRAL_REWARD_DAYS)
    return True, int(inviter_id)


def referral_count(user_id: int) -> tuple[int, int]:
    """(people invited, rewards earned) for /invite."""
    invited = _col.count_documents({"referred_by": str(user_id)})
    rewards = get_user(user_id).get("referral_rewards", 0)
    return invited, rewards


# ── Payments ─────────────────────────────────────────────────────────────────

def record_payment(user_id: int, stars: int, charge_id: str | None, payload: str | None) -> None:
    now = _now()
    _payments.insert_one({
        "user_id": str(user_id),
        "stars": int(stars),
        "telegram_payment_charge_id": charge_id,
        "payload": payload,
        "created_at": now,
    })
    _col.update_one(
        {"_id": str(user_id)},
        {"$inc": {"paid_count": 1, "stars_total": int(stars)}, "$set": {"last_paid_at": now}},
        upsert=True,
    )


# ── Admin stats ──────────────────────────────────────────────────────────────

def stats(now: datetime | None = None) -> dict:
    """Aggregate growth metrics for /stats (simple scan; fine at this scale)."""
    now = now or _now()
    day_ago, week_ago = now - timedelta(days=1), now - timedelta(days=7)
    total = new_24h = new_7d = activated = pro_active = payers = referred = 0
    by_source: dict[str, dict] = {}
    fields = {"source": 1, "created_at": 1, "analyses_total": 1, "pro_until": 1,
              "paid_count": 1, "referred_by": 1}
    for u in _col.find({}, fields):
        total += 1
        created = _aware(u.get("created_at"))
        if created and created >= day_ago:
            new_24h += 1
        if created and created >= week_ago:
            new_7d += 1
        is_active = (u.get("analyses_total") or 0) >= 1
        activated += is_active
        until = _aware(u.get("pro_until"))
        pro_active += bool(until and until > now)
        paid = (u.get("paid_count") or 0) >= 1
        payers += paid
        referred += bool(u.get("referred_by"))
        src = u.get("source") or "unknown"
        s = by_source.setdefault(src, {"users": 0, "activated": 0, "paid": 0})
        s["users"] += 1
        s["activated"] += is_active
        s["paid"] += paid

    payments = stars = pay_7d = stars_7d = 0
    for p in _payments.find({}, {"stars": 1, "created_at": 1}):
        payments += 1
        stars += p.get("stars", 0)
        created = _aware(p.get("created_at"))
        if created and created >= week_ago:
            pay_7d += 1
            stars_7d += p.get("stars", 0)

    return {
        "total": total, "new_24h": new_24h, "new_7d": new_7d,
        "activated": activated, "pro_active": pro_active, "payers": payers,
        "referred": referred, "payments": payments, "stars": stars,
        "payments_7d": pay_7d, "stars_7d": stars_7d,
        "by_source": dict(sorted(by_source.items(), key=lambda kv: -kv[1]["users"])),
    }


# ── PDF session storage (survives restarts / redeploys, auto-expires) ────────

def save_session(user_id: int, text: str):
    _sessions.update_one(
        {"_id": str(user_id)},
        {"$set": {"text": text, "updated_at": _now()}},
        upsert=True,
    )


def get_session(user_id: int) -> str | None:
    doc = _sessions.find_one({"_id": str(user_id)})
    return doc["text"] if doc else None
