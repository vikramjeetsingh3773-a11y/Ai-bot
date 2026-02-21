import os
import logging
from pathlib import Path
import random

from telegram import Update, InputFile
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

from bot.utils import load_dataset, find_matches, analyze_file, generate_placeholder_image

DATA_DIR = Path(__file__).resolve().parents[1] / 'data'

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello — I'm Ultra-Pro placeholder bot. Send a question, a file, or an image prompt."
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Commands:\n/start — greet\n/help — this message\nSend files to analyze (csv/pdf/docx/json/code)."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (update.message.text or '').strip()
    entries = load_dataset()
    if not text:
        await update.message.reply_text("Please send a text message describing what you want.")
        return
    matches = find_matches(text, entries, limit=2)
    if matches:
        # reply with top match summary
        m = matches[0]
        prompt_display = m.get('prompt')
        if not prompt_display and m.get('conversation'):
            try:
                prompt_display = m['conversation'][0].get('text', '')
            except Exception:
                prompt_display = ''
        reply = f"Matched sample: {m.get('id')} (type={m.get('type')})\nPrompt: {prompt_display}"
        # safe formatting
        try:
            # if response exists, include short snippet
            resp = m.get('response')
            if isinstance(resp, dict):
                snippet = str(list(resp.items())[:3])
            else:
                snippet = str(resp)[:200]
            reply += f"\n\nSnippet: {snippet}"
        except Exception:
            pass
        await update.message.reply_text(reply)
        return
    # fallback
    await update.message.reply_text(
        "I couldn't find a direct match — I can: (1) analyze files you upload, (2) generate placeholder images from prompts, or (3) summarize topics. Try: 'Analyze my sales CSV' or 'Generate cyberpunk city image'."
    )


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    fpath = DATA_DIR / 'uploads'
    fpath.mkdir(parents=True, exist_ok=True)
    out = fpath / doc.file_name
    await doc.get_file().download_to_drive(custom_path=str(out))
    result = analyze_file(out)
    await update.message.reply_text(f"Analyzed {doc.file_name}: {result}")


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    caption = (update.message.caption or '').strip()
    if not caption:
        await update.message.reply_text("Photo received. To generate an image from text, send a text prompt instead.")
        return
    # generate placeholder image from caption
    bio = generate_placeholder_image(caption)
    await update.message.reply_photo(photo=InputFile(bio, filename='generated.png'), caption="Placeholder image generated.")


def main():
    token = os.environ.get('TELEGRAM_TOKEN')
    if not token:
        logger.error('Set TELEGRAM_TOKEN environment variable to run the bot.')
        return
    app = ApplicationBuilder().token(token).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', help_cmd))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info('Starting bot...')
    app.run_polling()


if __name__ == '__main__':
    main()
