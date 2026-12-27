
import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
RENDER_URL = os.getenv("RENDER_EXTERNAL_URL")
PORT = int(os.getenv("PORT", "10000"))

videos = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Kerakli video kodini yuboring.\n"
        "Masalan: 1, 2, 3 yoki 10."
    )


async def receive_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    code = (update.message.caption or "").strip()

    if not code.isdigit():
        await update.message.reply_text(
            "Videoga izoh sifatida kod yozing. Masalan: 1"
        )
        return

    videos[code] = update.message.video.file_id

    await update.message.reply_text(
        f"{code}-kodli video saqlandi!"
    )


async def receive_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip()

    if not code.isdigit():
        return

    if code in videos:
        await update.message.reply_video(videos[code])
    else:
        await update.message.reply_text(
            "Bu kod bo‘yicha video topilmadi."
        )


if not BOT_TOKEN or not RENDER_URL:
    raise RuntimeError("BOT_TOKEN yoki RENDER_EXTERNAL_URL topilmadi")

app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.VIDEO, receive_video))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receive_number))

app.run_webhook(
    listen="0.0.0.0",
    port=PORT,
    url_path=BOT_TOKEN,
    webhook_url=f"{RENDER_URL.rstrip('/')}/{BOT_TOKEN}",
    drop_pending_updates=True
)
