import os
import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes
)
from scanner import scan_apk
from animations import send_animated_progress

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN = "8922201899:AAGjdUFCdOFOYSuuGDlxPoxmfA3hVJP8tSw"
STORAGE_GROUP_ID = -1003978690881  # Apna private group ID daalo

# ─────────────────────────────────────────────
# /start command
# ─────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg = (
        f"👋 *Namaste {user.first_name}!*\n\n"
        "🛡️ *APK Malware Scanner Bot* mein aapka swagat hai!\n\n"
        "📲 *Kaise use karein:*\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "1️⃣ Mujhe koi bhi `.apk` file bhejein\n"
        "2️⃣ Main usse deep scan karunga\n"
        "3️⃣ Aapko detailed malware report milegi\n\n"
        "⚡ *Kya scan karta hoon:*\n"
        "• 🦠 Known malware signatures\n"
        "• 🔐 Suspicious permissions\n"
        "• 🌐 Hidden network calls\n"
        "• 📦 Obfuscated code detection\n"
        "• 🔑 Hardcoded secrets/API keys\n\n"
        "📁 Abhi koi `.apk` file bhejein!"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


# ─────────────────────────────────────────────
# /help command
# ─────────────────────────────────────────────
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "🆘 *Help Guide*\n\n"
        "📤 *APK bhejne ka tarika:*\n"
        "• File ko directly is chat mein attach karein\n"
        "• Max size: 50MB\n\n"
        "📊 *Report mein kya hoga:*\n"
        "• ✅ Safe / ⚠️ Suspicious / 🚨 Malware — status\n"
        "• Permissions ki list (dangerous ones highlight)\n"
        "• Detected threats ki detail\n"
        "• Risk score (0-100)\n\n"
        "❓ Koi sawaal? @YourUsername pe contact karein"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")


# ─────────────────────────────────────────────
# APK file handler
# ─────────────────────────────────────────────
async def handle_apk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document

    # Sirf APK files accept karo
    if not doc.file_name.lower().endswith(".apk"):
        await update.message.reply_text(
            "⚠️ Sirf *.apk* files bhejein!\n"
            "Yeh file APK nahi lag rahi.",
            parse_mode="Markdown"
        )
        return

    # File size check (50MB limit)
    if doc.file_size > 50 * 1024 * 1024:
        await update.message.reply_text(
            "❌ File bahut badi hai!\n"
            "Maximum allowed size: *50MB*",
            parse_mode="Markdown"
        )
        return

    user = update.effective_user
    file_name = doc.file_name

    # ── Animation Phase 1: Receiving ──
    status_msg = await update.message.reply_text(
        "📥 *File receive ho rahi hai...*",
        parse_mode="Markdown"
    )

    # Download the APK
    os.makedirs("downloads", exist_ok=True)
    save_path = f"downloads/{doc.file_id}_{file_name}"
    tg_file = await context.bot.get_file(doc.file_id)
    await tg_file.download_to_drive(save_path)

    # ── Animation Phase 2: Scanning ──
    await send_animated_progress(status_msg, file_name)

    # ── Run the actual scan ──
    report = scan_apk(save_path, file_name)

    # ── Send report to user ──
    await status_msg.edit_text(report["message"], parse_mode="Markdown")

    # ── Forward file + report to storage group ──
    try:
        caption = (
            f"📁 *New APK Scanned*\n"
            f"👤 User: [{user.first_name}](tg://user?id={user.id})\n"
            f"🆔 User ID: `{user.id}`\n"
            f"📄 File: `{file_name}`\n"
            f"🛡️ Result: {report['status_emoji']} {report['status']}\n"
            f"🎯 Risk Score: {report['risk_score']}/100"
        )
        await context.bot.forward_message(
            chat_id=STORAGE_GROUP_ID,
            from_chat_id=update.effective_chat.id,
            message_id=update.message.message_id
        )
        await context.bot.send_message(
            chat_id=STORAGE_GROUP_ID,
            text=caption,
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"Storage group error: {e}")

    # Cleanup
    if os.path.exists(save_path):
        os.remove(save_path)


# ─────────────────────────────────────────────
# Non-APK message handler
# ─────────────────────────────────────────────
async def handle_other(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📲 Mujhe sirf *.apk* files bhejein scan ke liye!\n\n"
        "/start — Bot ki jankari\n"
        "/help — Help guide",
        parse_mode="Markdown"
    )


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_apk))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_other))

    logger.info("🤖 APK Scanner Bot chal raha hai...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
