import os
import hashlib
import hmac
import tempfile
import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    PreCheckoutQueryHandler,
    filters,
    ContextTypes,
)
from config import BOT_TOKEN, PRO_PRICE_STARS, FREE_DAILY_LIMIT, PRO_PERIOD_DAYS
import users
import ai
from pdf_parser import extract_text

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


LANG_DISPLAY = {
    "en": "English",
    "cn": "中文",
    "jp": "日本語",
    "bilingual": "双语 / Bilingual",
}

WELCOME = (
    "🧠 *Welcome to NeuraNote!*\n\n"
    "Your AI lecture companion for university students.\n\n"
    "Upload any lecture PDF and I'll instantly generate:\n"
    "📝 *Summary* — Core concepts & exam focus\n"
    "🗺️ *Mindmap* — Visual knowledge structure\n"
    "📚 *Questions* — Practice problems with explanations\n\n"
    "*Commands:*\n"
    "/lang `en|cn|jp|bilingual` — Set output language\n"
    "/status — Check your plan\n"
    "/pro — Pro plan details\n"
    "/buy — Upgrade to Pro (Telegram Stars)\n"
    "/help — Show this message\n\n"
    "🆓 *Free:* 1 PDF per day\n"
    f"⭐ *Pro:* Unlimited PDFs — {PRO_PRICE_STARS} Stars / month\n\n"
    "Send me a PDF to get started! 🚀"
)


UPSELL = (
    f"⭐ Upgrade to *Pro* for unlimited PDFs — {PRO_PRICE_STARS} Telegram Stars / month.\n"
    "👉 /buy to upgrade · /pro for details"
)


def _fmt(dt) -> str:
    return dt.strftime("%Y-%m-%d %H:%M UTC")


def _upsell(user_id: int) -> str:
    if users.pro_expired(user_id):
        return (
            f"⌛ Your Pro plan expired on {_fmt(users.pro_until(user_id))}.\n"
            f"👉 /buy to renew for another month ({PRO_PRICE_STARS} ⭐)."
        )
    return UPSELL


# ── Command handlers ──────────────────────────────────────────────────────────

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users.get_user(update.effective_user.id)
    await update.message.reply_text(WELCOME, parse_mode="Markdown")


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME, parse_mode="Markdown")


async def cmd_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    valid = ("en", "cn", "jp", "bilingual")
    args = context.args

    if not args or args[0] not in valid:
        await update.message.reply_text(
            "Usage: `/lang <option>`\n\n"
            "• `en` — English\n"
            "• `cn` — 中文\n"
            "• `jp` — 日本語\n"
            "• `bilingual` — 双语 / Bilingual",
            parse_mode="Markdown",
        )
        return

    lang = args[0]
    users.set_lang(update.effective_user.id, lang)
    await update.message.reply_text(
        f"✅ Language set to *{LANG_DISPLAY[lang]}*",
        parse_mode="Markdown",
    )


async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if users.is_pro(uid):
        await update.message.reply_text(
            "⭐ *NeuraNote Pro*\n\nYou have unlimited PDF analyses.\n"
            f"Active until: *{_fmt(users.pro_until(uid))}*\n\n"
            "Use /buy to extend by another month.",
            parse_mode="Markdown",
        )
    else:
        remaining = users.remaining_today(update.effective_user.id)
        await update.message.reply_text(
            f"🆓 *Free Plan*\n\n"
            f"PDFs remaining today: *{remaining}/{FREE_DAILY_LIMIT}*\n\n"
            + _upsell(uid),
            parse_mode="Markdown",
        )


async def cmd_pro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    if users.is_pro(uid):
        await update.message.reply_text(
            "⭐ You're on *NeuraNote Pro* until "
            f"*{_fmt(users.pro_until(uid))}*.\nUse /buy to add another month.",
            parse_mode="Markdown",
        )
        return
    await update.message.reply_text(
        "⭐ *NeuraNote Pro*\n\n"
        "Unlock the full experience:\n"
        "• Unlimited PDF analyses\n"
        "• All languages (CN / EN / JP / Bilingual)\n\n"
        f"💰 *{PRO_PRICE_STARS} Telegram Stars / {PRO_PERIOD_DAYS} days* (~$5)\n"
        "No auto-renewal — buy again to extend.\n\n"
        "👉 Tap /buy to pay with Telegram Stars.",
        parse_mode="Markdown",
    )


async def cmd_buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_invoice(
        chat_id=update.effective_chat.id,
        title="NeuraNote Pro (1 month)",
        description=f"{PRO_PERIOD_DAYS} days of unlimited PDF analyses. Extends your current plan if active. No auto-renewal.",
        payload="pro_upgrade",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice("NeuraNote Pro (1 month)", PRO_PRICE_STARS)],
    )


async def handle_pre_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)


async def handle_successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    until = users.extend_pro(user_id)
    await update.message.reply_text(
        "🎉 *Welcome to NeuraNote Pro!*\n\n"
        "You now have unlimited PDF analyses.\n"
        f"Active until: *{_fmt(until)}*\n"
        "Upload a PDF to get started!",
        parse_mode="Markdown",
    )


# ── PDF handler ───────────────────────────────────────────────────────────────

async def handle_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = users.get_user(user_id)

    if not users.can_analyze(user_id):
        await update.message.reply_text(
            "⚠️ *Daily limit reached*\n\n"
            f"Free users get {FREE_DAILY_LIMIT} PDF analysis per day.\n\n"
            + _upsell(user_id),
            parse_mode="Markdown",
        )
        return

    status = await update.message.reply_text("⏳ Downloading PDF...")
    fd, file_path = tempfile.mkstemp(prefix="temp_", suffix=".pdf")
    os.close(fd)

    try:
        tg_file = await update.message.document.get_file()
        await tg_file.download_to_drive(file_path)

        await status.edit_text("🔍 Extracting text from PDF...")
        text = extract_text(file_path)

        if len(text.strip()) < 50:
            await status.edit_text(
                "❌ Couldn't extract text from this PDF.\n"
                "Please upload a text-based PDF (not a scanned image)."
            )
            return

        users.save_session(user_id, text)
        users.record_analysis(user_id)

        word_count = len(text.split())
        lang_label = LANG_DISPLAY.get(user["lang"], "English")

        await status.edit_text(
            f"✅ *PDF ready!*\n\n"
            f"📄 {update.message.document.file_name}\n"
            f"📊 ~{word_count:,} words extracted\n"
            f"🌐 Output language: {lang_label}\n\n"
            f"What would you like to generate?",
            reply_markup=_make_keyboard(),
            parse_mode="Markdown",
        )

    except Exception as e:
        logger.exception("PDF handler error: %s", type(e).__name__)
        await status.edit_text("❌ Error processing PDF. Please try again.")
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


# ── Inline button handler ─────────────────────────────────────────────────────

ACTION_LABELS = {
    "summary": "📝 Generating summary...",
    "mindmap": "🗺️ Generating mindmap...",
    "questions": "📚 Generating practice questions...",
}


def _make_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📝 Summary", callback_data="summary"),
            InlineKeyboardButton("🗺️ Mindmap", callback_data="mindmap"),
        ],
        [
            InlineKeyboardButton("📚 Practice Questions", callback_data="questions"),
        ],
    ])


async def handle_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    action = query.data

    text = users.get_session(user_id)
    if text is None:
        await query.edit_message_text(
            "❌ Session expired. Please upload your PDF again."
        )
        return

    lang = users.get_user(user_id)["lang"]

    await query.edit_message_text(
        ACTION_LABELS.get(action, "⏳ Processing..."),
        reply_markup=None,
    )

    try:
        if action == "summary":
            result = await ai.get_summary(text, lang)
            await query.message.reply_text("📝 Summary\n\n" + result[:4000])
            if len(result) > 4000:
                for chunk in [result[i:i+4000] for i in range(4000, len(result), 4000)]:
                    await query.message.reply_text(chunk)

        elif action == "mindmap":
            mermaid_code = await ai.get_mindmap(text, lang)
            img_url = ai.mermaid_to_img_url(mermaid_code)
            try:
                await query.message.reply_photo(
                    photo=img_url,
                    caption="🗺️ Knowledge Mindmap — generated by NeuraNote",
                )
            except Exception:
                await query.message.reply_text(
                    "🗺️ Mindmap (copy into mermaid.live to visualize):\n\n"
                    + f"```\n{mermaid_code[:3500]}\n```",
                    parse_mode="Markdown",
                )

        elif action == "questions":
            result = await ai.get_questions(text, lang)
            await query.message.reply_text("📚 Practice Questions\n\n" + result[:4000])
            if len(result) > 4000:
                for chunk in [result[i:i+4000] for i in range(4000, len(result), 4000)]:
                    await query.message.reply_text(chunk)

        await query.edit_message_text(
            "✅ Done! Choose another action:",
            reply_markup=_make_keyboard(),
        )

    except Exception as e:
        logger.exception("Button handler error: %s", type(e).__name__)
        await query.edit_message_text(
            f"❌ Error generating content. Please try again.\n\n({type(e).__name__})",
            reply_markup=_make_keyboard(),
        )


async def _send_long(query, text: str):
    """Send text, splitting at 4000 chars if needed."""
    limit = 4000
    if len(text) <= limit:
        await query.edit_message_text(text)
        return

    chunks = [text[i : i + limit] for i in range(0, len(text), limit)]
    await query.edit_message_text(chunks[0])
    for chunk in chunks[1:]:
        await query.message.reply_text(chunk)


# ── Entry point ───────────────────────────────────────────────────────────────

def build_app() -> Application:
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("lang", cmd_lang))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("pro", cmd_pro))
    app.add_handler(CommandHandler("buy", cmd_buy))
    app.add_handler(PreCheckoutQueryHandler(handle_pre_checkout))
    app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, handle_successful_payment))
    app.add_handler(MessageHandler(filters.Document.PDF, handle_pdf))
    app.add_handler(CallbackQueryHandler(handle_button))
    return app


def webhook_base_url() -> str | None:
    """Public base URL for webhook mode. Render sets RENDER_EXTERNAL_URL automatically."""
    url = os.environ.get("WEBHOOK_URL") or os.environ.get("RENDER_EXTERNAL_URL")
    return url.rstrip("/") if url else None


def webhook_secret() -> str:
    """Secret used both as the URL path and the X-Telegram-Bot-Api-Secret-Token header.

    Telegram allows only A-Z a-z 0-9 _ - (1-256 chars) for the header, so we hash
    WEBHOOK_SECRET (or the bot token as a fallback) into a hex string.
    """
    seed = os.environ.get("WEBHOOK_SECRET") or ("nnb-webhook:" + BOT_TOKEN)
    return hashlib.sha256(seed.encode()).hexdigest()


async def run_webhook(base_url: str) -> None:
    """Run an aiohttp server: POST /<secret> receives updates, GET / and /healthz return 200."""
    from aiohttp import web

    port = int(os.environ.get("PORT", "10000"))
    secret = webhook_secret()
    path = f"/tg/{secret[:32]}"
    app = build_app()

    async def health(_request):
        return web.Response(text="ok")

    async def telegram_update(request):
        token = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if not hmac.compare_digest(token, secret):
            return web.Response(status=403)
        try:
            data = await request.json()
        except Exception:
            return web.Response(status=400)
        await app.update_queue.put(Update.de_json(data, app.bot))
        return web.Response(text="ok")

    web_app = web.Application()
    web_app.router.add_get("/", health)
    web_app.router.add_get("/healthz", health)
    web_app.router.add_post(path, telegram_update)

    runner = web.AppRunner(web_app, access_log=None)  # don't log the secret path
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)

    async with app:
        await app.start()
        await site.start()
        await app.bot.set_webhook(
            url=base_url + path,
            secret_token=secret,
            allowed_updates=Update.ALL_TYPES,
        )
        logger.info("NeuraNote Bot running in webhook mode on port %d", port)
        stop = asyncio.Event()
        loop = asyncio.get_running_loop()
        import signal
        for sig in (signal.SIGINT, signal.SIGTERM):  # Render sends SIGTERM on redeploy
            try:
                loop.add_signal_handler(sig, stop.set)
            except NotImplementedError:
                pass
        try:
            await stop.wait()
        finally:
            await runner.cleanup()
            await app.stop()


def main():
    base_url = webhook_base_url()
    if base_url:
        asyncio.run(run_webhook(base_url))
        return

    app = build_app()
    logger.info("NeuraNote Bot is running (polling)...")
    # run_polling removes any existing webhook first
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    main()
