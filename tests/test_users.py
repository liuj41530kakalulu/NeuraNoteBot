from datetime import timedelta


def test_parse_start_payload(users_mod):
    p = users_mod.parse_start_payload
    assert p(None) == (None, None)
    assert p("v2ex") == ("v2ex", None)
    assert p("X_JP") == ("x_jp", None)
    assert p("ref_123") == ("ref", 123)
    assert p("ref_abc") == (None, None)
    assert p("bad payload!") == (None, None)
    assert p("a" * 65) == (None, None)


def test_register_records_source_first_touch(users_mod):
    u, created = users_mod.register_user(1, "v2ex", "zh-hans")
    assert created and u["source"] == "v2ex" and u["lang"] == "cn"
    u, created = users_mod.register_user(1, "reddit", "en")
    assert not created and u["source"] == "v2ex"
    u, _ = users_mod.register_user(2, None, "ja")
    assert u["source"] == "direct" and u["lang"] == "jp"


def test_first_day_allowance_then_daily(users_mod):
    users_mod.register_user(10, None, "en")
    assert users_mod.remaining_today(10) == 3
    for _ in range(3):
        assert users_mod.can_analyze(10)
        users_mod.record_analysis(10)
    assert not users_mod.can_analyze(10)
    # Next day: back to the normal free limit
    users_mod._col.update_one({"_id": "10"}, {"$set": {"first_date": "2000-01-01", "last_date": "2000-01-01"}})
    assert users_mod.remaining_today(10) == 1


def test_legacy_user_without_first_date_gets_normal_limit(users_mod):
    users_mod._col.insert_one({"_id": "11", "lang": "en", "is_pro": False, "daily_count": 0, "last_date": "2000-01-01"})
    assert users_mod.remaining_today(11) == 1


def test_referral_reward_once_and_both_sides(users_mod):
    users_mod.register_user(100, None, "en")
    u, _ = users_mod.register_user(200, "ref_100", "en")
    assert u["referred_by"] == "100" and u["source"] == "ref"
    assert users_mod.maybe_reward_referral(200) == (False, None)  # no analysis yet
    users_mod.record_analysis(200)
    assert users_mod.maybe_reward_referral(200) == (True, 100)
    assert users_mod.is_pro(100) and users_mod.is_pro(200)
    users_mod.record_analysis(200)
    assert users_mod.maybe_reward_referral(200) == (False, None)  # only once
    assert users_mod.referral_count(100) == (1, 1)


def test_self_and_unknown_referral_ignored(users_mod):
    u, _ = users_mod.register_user(300, "ref_300", "en")
    assert "referred_by" not in u
    u, _ = users_mod.register_user(301, "ref_999999", "en")
    assert "referred_by" not in u and u["source"] == "ref_invalid"


def test_referral_cap(users_mod, monkeypatch):
    monkeypatch.setattr(users_mod, "REFERRAL_MAX_REWARDS", 1)
    users_mod.register_user(1000, None, "en")
    for invitee in (1001, 1002):
        users_mod.register_user(invitee, "ref_1000", "en")
        users_mod.record_analysis(invitee)
    assert users_mod.maybe_reward_referral(1001) == (True, 1000)
    assert users_mod.maybe_reward_referral(1002) == (True, None)
    assert users_mod.get_user(1000)["referral_rewards"] == 1


def test_pro_stacking(users_mod):
    users_mod.register_user(5, None, "en")
    a = users_mod.extend_pro(5, 3)
    b = users_mod.extend_pro(5, 30)
    assert abs((b - a) - timedelta(days=30)) < timedelta(seconds=1)  # Mongo stores ms precision


def test_stats(users_mod):
    users_mod.register_user(1, "v2ex", "en")
    users_mod.register_user(2, "v2ex", "en")
    users_mod.register_user(3, "ref_1", "en")
    users_mod.record_analysis(1)
    users_mod.record_payment(1, 250, "charge_1", "pro_upgrade")
    s = users_mod.stats()
    assert s["total"] == 3 and s["activated"] == 1 and s["payers"] == 1
    assert s["stars"] == 250 and s["payments"] == 1 and s["referred"] == 1
    assert s["by_source"]["v2ex"] == {"users": 2, "activated": 1, "paid": 1}
    assert s["new_24h"] == 3
