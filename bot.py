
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

video_id = None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Davomini olish uchun 9 raqamini yuboring!"
    )


async def receive_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global video_id

    if update.effective_user.id != ADMIN_ID:
        return

    if update.message.video:
        video_id = update.message.video.file_id
        await update.message.reply_text("Video saqlandi!")


async def receive_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "9":
        if video_id:
            await update.message.reply_video(video_id)
        else:
            await update.message.reply_text(
                "Video hali yuklanmagan."
            )


if not BOT_TOKEN or not RENDER_URL:
    raise RuntimeError("BOT_TOKEN yoki RENDER_EXTERNAL_URL topilmadi")

app = (
    ApplicationBuilder()
    .token(BOT_TOKEN)
    .build()
)

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.VIDEO, receive_video))
app.add_handler(MessageHandler(filters.TEXT, receive_number))

app.run_webhook(
    listen="0.0.0.0",
    port=PORT,
    url_path=BOT_TOKEN,
    webhook_url=f"{RENDER_URL.rstrip('/')}/{BOT_TOKEN}",
    drop_pending_updates=True
)

