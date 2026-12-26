import os
import sqlite3
import secrets
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# =========================
# BOT CONFIGURATION
# =========================

TOKEN = os.getenv("9251448757:AAH68TWm1ZRWXMNQiLyBzEnQRNAfvbeaStY")
ADMIN_ID = 5407183353

# =========================
# LOGGING
# =========================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# =========================
# DATABASE
# =========================

db = sqlite3.connect(
    "files.db",
    check_same_thread=False
)

db.execute("""
CREATE TABLE IF NOT EXISTS files (
    code TEXT PRIMARY KEY,
    file_id TEXT NOT NULL,
    file_name TEXT
)
""")

db.commit()


# =========================
# START COMMAND
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if context.args:
        code = context.args[0]

        result = db.execute(
            "SELECT file_id FROM files WHERE code = ?",
            (code,)
        ).fetchone()

        if result:
            await update.message.reply_document(
                document=result[0]
            )
        else:
            await update.message.reply_text(
                "Sorry! File not found."
            )

    else:
        await update.message.reply_text(
            "Welcome to our Telegram File Sharing Bot!\n\n"
            "Send /help to see available commands."
        )


# =========================
# HELP COMMAND
# =========================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "BOT COMMANDS\n\n"
        "/start - Start the bot\n"
        "/help - Show help\n"
        "/stats - Total uploaded files (Admin)\n"
        "/delete CODE - Delete a file (Admin)\n\n"
        "Admin can upload documents directly."
    )


# =========================
# FILE UPLOAD
# =========================

async def upload_file(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text(
            "You are not authorized to upload files."
        )
        return

    document = update.message.document

    code = secrets.token_urlsafe(12)

    db.execute(
        """
        INSERT INTO files (code, file_id, file_name)
        VALUES (?, ?, ?)
        """,
        (
            code,
            document.file_id,
            document.file_name or "Unknown"
        )
    )

    db.commit()

    bot = await context.bot.get_me()

    link = f"https://t.me/{bot.username}?start={code}"

    await update.message.reply_text(
        "File uploaded successfully!\n\n"
        f"File: {document.file_name or 'Unknown'}\n\n"
        f"Download Link:\n{link}"
    )


# =========================
# ADMIN STATISTICS
# =========================

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        return

    count = db.execute(
        "SELECT COUNT(*) FROM files"
    ).fetchone()[0]

    await update.message.reply_text(
        f"Total Uploaded Files: {count}"
    )


# =========================
# DELETE FILE
# =========================

async def delete_file(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        return

    if not context.args:
        await update.message.reply_text(
            "Usage:\n/delete FILE_CODE"
        )
        return

    code = context.args[0]

    cursor = db.execute(
        "DELETE FROM files WHERE code = ?",
        (code,)
    )

    db.commit()

    if cursor.rowcount:
        await update.message.reply_text(
            "File deleted successfully!"
        )
    else:
        await update.message.reply_text(
            "File code not found."
        )

