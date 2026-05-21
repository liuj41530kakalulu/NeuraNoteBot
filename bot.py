import os
import logging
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
from config import BOT_TOKEN, PRO_PRICE_STARS
import users
import ai
from pdf_parser import extract_text

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Temporary in-memory PDF text store per user
pdf_sessions: dict[int, str] = {}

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
    "/pro — Upgrade to Pro\n"
    "/help — Show this message\n\n"
    "🆓 *Free:* 1 PDF per day\n"
    "⭐ *Pro:* Unlimited + stronger AI\n\n"
    "Send me a PDF to get started! 🚀"
)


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
    user = users.get_user(update.effective_user.id)
    if user["is_pro"]:
        await update.message.reply_text(
            "⭐ *NeuraNote Pro*\n\nYou have unlimited PDF analyses.",
            parse_mode="Markdown",
        )
    else:
        today_count = user["daily_count"] if user["last_date"] == str(__import__("datetime").date.today()) else 0
        remaining = max(0, 1 - today_count)
        await update.message.reply_text(
            f"🆓 *Free Plan*\n\n"
            f"PDFs remaining today: *{remaining}/1*\n\n"
            f"Use /buy to upgrade to Pro ⭐",
            parse_mode="Markdown",
        )


async def cmd_pro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = users.get_user(update.effective_user.id)
    if user["is_pro"]:
        await update.message.reply_text(
            "⭐ You're already on *NeuraNote Pro*! Enjoy unlimited access.",
            parse_mode="Markdown",
        )
        return
    await update.message.reply_text(
        "⭐ *NeuraNote Pro*\n\n"
        "Unlock the full experience:\n"
        "• Unlimited PDF analyses\n"
        "• All languages (CN / EN / JP / Bilingual)\n\n"
        f"💰 *{PRO_PRICE_STARS} Telegram Stars* (~$5)\n\n"
        "Use /buy to upgrade now!",
        parse_mode="Markdown",
    )


async def cmd_buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = users.get_user(update.effective_user.id)
    if user["is_pro"]:
        await update.message.reply_text(
            "⭐ You're already on *NeuraNote Pro*!",
            parse_mode="Markdown",
        )
        return

    await context.bot.send_invoice(
        chat_id=update.effective_chat.id,
        title="NeuraNote Pro",
        description="Unlimited PDF analyses · All languages · No daily limits",
        payload="pro_upgrade",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice("NeuraNote Pro (1 month)", PRO_PRICE_STARS)],
    )


async def handle_pre_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)


async def handle_successful_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    users.set_pro(user_id)
    await update.message.reply_text(
        "🎉 *Welcome to NeuraNote Pro!*\n\n"
        "You now have unlimited PDF analyses.\n"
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
            "Free users get 1 PDF analysis per day.\n"
            "Use /pro to unlock unlimited access!",
            parse_mode="Markdown",
        )
        return

    status = await update.message.reply_text("⏳ Downloading PDF...")
    file_path = f"temp_{user_id}.pdf"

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

        pdf_sessions[user_id] = text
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
        logger.error(f"PDF handler error: {e}")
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

    if user_id not in pdf_sessions:
        await query.edit_message_text(
            "❌ Session expired. Please upload your PDF again."
        )
        return

    text = pdf_sessions[user_id]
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
        logger.error(f"Button handler error: {e}")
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

def main():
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

    logger.info("NeuraNote Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    import asyncio
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    main()
