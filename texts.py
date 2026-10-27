"""User-facing onboarding / growth texts in en / cn / jp (HTML parse mode)."""
from config import PRO_PRICE_STARS, FREE_DAILY_LIMIT, FIRST_DAY_FREE_LIMIT, REFERRAL_REWARD_DAYS


def ui_lang(lang: str | None) -> str:
    """Map a user's output language to a UI language (bilingual -> cn)."""
    return {"cn": "cn", "jp": "jp", "bilingual": "cn"}.get(lang or "en", "en")


T = {
    "welcome": {
        "en": (
            "🧠 <b>Welcome to NeuraNote!</b>\n\n"
            "Send me a lecture PDF and I'll make:\n"
            "📝 <b>Summary</b> — core concepts &amp; exam focus\n"
            "🗺️ <b>Mind map</b> — the structure as an image\n"
            "📚 <b>Practice questions</b> — with explanations\n\n"
            "Output in English / 中文 / 日本語 / bilingual.\n\n"
            "🆓 Free: {free} PDF per day{trial}\n"
            "⭐ Pro: unlimited — {price} Stars / 30 days, no auto-renewal\n\n"
            "👇 Start by sending a PDF, or tap a button."
        ),
        "cn": (
            "🧠 <b>欢迎使用 NeuraNote！</b>\n\n"
            "把讲义 PDF 发给我，我会生成：\n"
            "📝 <b>摘要</b>：核心概念和考试重点\n"
            "🗺️ <b>思维导图</b>：知识结构图片\n"
            "📚 <b>练习题</b>：附带解析\n\n"
            "支持 中文 / 日本語 / English / 双语 输出。\n\n"
            "🆓 免费：每天 {free} 份 PDF{trial}\n"
            "⭐ Pro：不限次数，{price} Stars / 30 天，不自动续费\n\n"
            "👇 直接发一份 PDF 试试，或者点下面的按钮。"
        ),
        "jp": (
            "🧠 <b>NeuraNote へようこそ！</b>\n\n"
            "講義PDFを送るだけで：\n"
            "📝 <b>要約</b>：重要概念・試験ポイント\n"
            "🗺️ <b>マインドマップ</b>：知識の構造を画像で\n"
            "📚 <b>練習問題</b>：解説付き\n\n"
            "日本語 / 中文 / English / バイリンガル出力に対応。\n\n"
            "🆓 無料：1日 {free} PDF{trial}\n"
            "⭐ Pro：無制限、{price} Stars / 30日（自動更新なし）\n\n"
            "👇 PDFを送るか、下のボタンをタップしてください。"
        ),
    },
    "trial": {
        "en": "\n🎁 Today only: {n} free PDFs for new users!",
        "cn": "\n🎁 新用户首日福利：今天可以免费用 {n} 份！",
        "jp": "\n🎁 初日特典：今日は {n} PDFまで無料！",
    },
    "invited": {
        "en": "🤝 You were invited by a friend. Analyze your first PDF and you both get {days} days of Pro!",
        "cn": "🤝 你是被朋友邀请来的。完成第一份 PDF 分析后，你们俩都能获得 {days} 天 Pro！",
        "jp": "🤝 友達からの招待です。最初のPDFを解析すると、2人とも Pro {days}日分がもらえます！",
    },
    "btn_howto": {"en": "📄 How to use", "cn": "📄 怎么用", "jp": "📄 使い方"},
    "btn_lang": {"en": "🌐 Language", "cn": "🌐 输出语言", "jp": "🌐 出力言語"},
    "btn_pro": {"en": "⭐ Pro", "cn": "⭐ Pro", "jp": "⭐ Pro"},
    "btn_invite": {"en": "🎁 Invite friends", "cn": "🎁 邀请好友", "jp": "🎁 友達を招待"},
    "btn_share": {"en": "📤 Share with a friend", "cn": "📤 分享给同学", "jp": "📤 友達にシェア"},
    "howto": {
        "en": (
            "📄 <b>How to use</b>\n\n"
            "1. Send a lecture PDF (text-based, not a scan) as a file.\n"
            "2. Tap Summary, Mind map or Practice questions.\n"
            "3. Change the output language any time with /lang.\n\n"
            "/status shows what you have left today."
        ),
        "cn": (
            "📄 <b>使用方法</b>\n\n"
            "1. 以文件形式发送讲义 PDF（需要是文字版，扫描件不行）。\n"
            "2. 点「摘要」「思维导图」或「练习题」。\n"
            "3. 随时用 /lang 切换输出语言。\n\n"
            "/status 查看今天的剩余次数。"
        ),
        "jp": (
            "📄 <b>使い方</b>\n\n"
            "1. 講義PDF（スキャンではなくテキスト入りのもの）をファイルとして送信。\n"
            "2. 「要約」「マインドマップ」「練習問題」をタップ。\n"
            "3. 出力言語は /lang でいつでも変更できます。\n\n"
            "/status で今日の残り回数を確認できます。"
        ),
    },
    "choose_lang": {
        "en": "🌐 Choose the output language:",
        "cn": "🌐 选择输出语言：",
        "jp": "🌐 出力言語を選んでください：",
    },
    "invite": {
        "en": (
            "🎁 <b>Invite friends, get Pro</b>\n\n"
            "When a friend joins with your link and analyzes their first PDF, "
            "you <b>both</b> get {days} days of Pro (up to {cap} rewards).\n\n"
            "Your link:\n{link}\n\n"
            "Invited so far: {invited} · rewards earned: {rewards}"
        ),
        "cn": (
            "🎁 <b>邀请好友，免费得 Pro</b>\n\n"
            "朋友通过你的链接加入，并完成第一份 PDF 分析后，"
            "你们<b>两个人</b>都能获得 {days} 天 Pro（最多奖励 {cap} 次）。\n\n"
            "你的专属链接：\n{link}\n\n"
            "已邀请：{invited} 人 · 已获得奖励：{rewards} 次"
        ),
        "jp": (
            "🎁 <b>友達を招待して Pro をゲット</b>\n\n"
            "あなたのリンクから参加した友達が最初のPDFを解析すると、"
            "<b>2人とも</b> Pro {days}日分がもらえます（最大 {cap} 回）。\n\n"
            "あなたの招待リンク：\n{link}\n\n"
            "招待した人数：{invited} 人 · 獲得した特典：{rewards} 回"
        ),
    },
    "share_text": {
        "en": "I use NeuraNote to turn lecture PDFs into summaries, mind maps and practice questions. Try it:",
        "cn": "我在用 NeuraNote 把讲义 PDF 变成摘要、思维导图和练习题，推荐你试试：",
        "jp": "NeuraNote で講義PDFを要約・マインドマップ・練習問題にしています。おすすめ：",
    },
    "reward_invitee": {
        "en": "🎉 Referral bonus: you got {days} days of Pro!",
        "cn": "🎉 邀请奖励：你获得了 {days} 天 Pro！",
        "jp": "🎉 招待特典：Pro {days}日分を獲得しました！",
    },
    "reward_inviter": {
        "en": "🎉 A friend you invited just analyzed their first PDF — you got {days} days of Pro!",
        "cn": "🎉 你邀请的朋友完成了第一份 PDF 分析，你获得了 {days} 天 Pro！",
        "jp": "🎉 招待した友達が最初のPDFを解析しました。Pro {days}日分を獲得！",
    },
    "invite_hint": {
        "en": "🎁 Or /invite a friend — you both get {days} days of Pro.",
        "cn": "🎁 也可以用 /invite 邀请好友，你们俩都能得到 {days} 天 Pro。",
        "jp": "🎁 /invite で友達を招待すると、2人とも Pro {days}日分がもらえます。",
    },
}


def t(key: str, lang: str | None, **kw) -> str:
    entry = T[key]
    s = entry.get(ui_lang(lang), entry["en"])
    defaults = {
        "free": FREE_DAILY_LIMIT,
        "price": PRO_PRICE_STARS,
        "days": REFERRAL_REWARD_DAYS,
        "n": FIRST_DAY_FREE_LIMIT,
    }
    defaults.update(kw)
    return s.format(**defaults) if "{" in s else s
