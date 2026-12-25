from types import SimpleNamespace
from urllib.parse import unquote


def test_bot_imports_and_handlers(users_mod):
    import bot
    app = bot.build_app()
    cmds = set()
    for group in app.handlers.values():
        for h in group:
            cmds |= set(getattr(h, "commands", ()))
    assert {"start", "help", "invite", "stats", "buy", "status"} <= cmds


def test_admin_ids_parsed():
    import config
    assert config.ADMIN_IDS == {42, 7}


def test_links_and_stats_format(users_mod):
    import bot
    ctx = SimpleNamespace(bot=SimpleNamespace(username="NeuraNoteBot"))
    assert bot.invite_link(ctx, 5) == "https://t.me/NeuraNoteBot?start=ref_5"
    url = bot.share_url(ctx, 5, "cn")
    assert url.startswith("https://t.me/share/url?url=")
    assert "start=ref_5" in unquote(url)
    users_mod.register_user(1, "v2ex", "en")
    out = bot.format_stats(users_mod.stats())
    assert "v2ex: 1 / 0 / 0" in out


def test_texts_all_languages():
    from texts import T, t
    for key, entry in T.items():
        assert set(entry) == {"en", "cn", "jp"}, key
    assert "3" in t("trial", "bilingual")
    assert t("welcome", "jp", trial="").startswith("🧠")


class _Msg:
    def __init__(self):
        self.sent = []

    async def reply_text(self, text, **kw):
        self.sent.append((text, kw))


def _update(uid, lang_code="zh-hans"):
    msg = _Msg()
    user = SimpleNamespace(id=uid, language_code=lang_code)
    return SimpleNamespace(effective_user=user, message=msg), msg


def test_cmd_start_onboarding_and_referral(users_mod):
    import asyncio
    import bot
    ctx = SimpleNamespace(args=[], bot=SimpleNamespace(username="NeuraNoteBot"))
    upd, msg = _update(1)
    asyncio.run(bot.cmd_start(upd, ctx))
    text, kw = msg.sent[0]
    assert kw["parse_mode"] == "HTML" and kw["reply_markup"] is not None
    assert users_mod.get_user(1)["lang"] == "cn"

    ctx.args = ["ref_1"]
    upd, msg = _update(2, "ja")
    asyncio.run(bot.cmd_start(upd, ctx))
    assert len(msg.sent) == 2  # welcome + "you were invited"
    assert users_mod.get_user(2)["referred_by"] == "1"


def test_stats_admin_only(users_mod):
    import asyncio
    import bot
    ctx = SimpleNamespace(args=[], bot=SimpleNamespace(username="NeuraNoteBot"))
    upd, msg = _update(999)
    asyncio.run(bot.cmd_stats(upd, ctx))
    assert msg.sent == []
    upd, msg = _update(42)
    asyncio.run(bot.cmd_stats(upd, ctx))
    assert "NeuraNote stats" in msg.sent[0][0]


def test_cmd_invite(users_mod):
    import asyncio
    import bot
    ctx = SimpleNamespace(args=[], bot=SimpleNamespace(username="NeuraNoteBot"))
    upd, msg = _update(5)
    users_mod.register_user(5, None, "en")
    asyncio.run(bot.cmd_invite(upd, ctx))
    assert "https://t.me/NeuraNoteBot?start=ref_5" in msg.sent[0][0]


def test_pdf_filename_with_underscore_is_escaped(users_mod, monkeypatch):
    """An unescaped "_" in a file name makes Telegram reject the Markdown message."""
    import asyncio
    import bot
    edits = []

    class Status:
        async def edit_text(self, text, **kw):
            edits.append((text, kw))

    class TgFile:
        async def download_to_drive(self, path):
            pass

    class Document:
        file_name = "lecture_1.pdf"

        async def get_file(self):
            return TgFile()

    class Message:
        document = Document()

        async def reply_text(self, text, **kw):
            return Status()

    monkeypatch.setattr(bot, "extract_text", lambda path: "lecture text " * 20)
    monkeypatch.setattr(bot.users, "save_session", lambda *a: None)
    users_mod.register_user(77, None, "en")
    upd = SimpleNamespace(effective_user=SimpleNamespace(id=77), message=Message())
    asyncio.run(bot.handle_pdf(upd, SimpleNamespace(bot=None)))
    text, kw = edits[-1]
    assert kw["parse_mode"] == "Markdown"
    assert "lecture\\_1.pdf" in text
