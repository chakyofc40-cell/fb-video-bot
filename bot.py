from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp
import os

# Token මෙතන දාන්න (Railway එකේ variable වලින් එනවා)
TOKEN = os.getenv("TOKEN")

if not os.path.exists("downloads"):
    os.makedirs("downloads")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 FB Video Downloader Bot!\n\n"
        "Facebook video link එකක් යවන්න, මම download කරලා දෙන්නම්! 📥"
    )

async def download_video(url, chat_id, context):
    ydl_opts = {
        'outtmpl': 'downloads/%(title)s.%(ext)s',
        'format': 'best[height<=720]',
        'noplaylist': True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        with open(file_path, 'rb') as video:
            await context.bot.send_video(chat_id=chat_id, video=video, caption=info.get('title', 'Video'))

        os.remove(file_path)
        await context.bot.send_message(chat_id, "✅ Download complete!")

    except Exception as e:
        await context.bot.send_message(chat_id, f"❌ Error: {str(e)}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if "facebook.com" in text or "fb.watch" in text:
        await update.message.reply_text("⏳ Downloading... ටිකක් ඉන්න...")
        await download_video(text, update.message.chat_id, context)
    else:
        await update.message.reply_text("🚫 කරුණාකර valid Facebook video link එකක් යවන්න.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot is running on Railway...")
    app.run_polling()

if __name__ == '__main__':
    main()