import os
import json
import random
import logging

from telegram import Update, ReactionTypeEmoji
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.error import TelegramError

# ==================================
# SMART REPLY ASSISTANT
# ==================================

TOKEN = os.getenv("BOT_TOKEN")

ADMIN_IDS = [
    int(x) for x in os.getenv("ADMIN_IDS", "").split(",")
    if x.strip().isdigit()
]

CHANNEL_LINK = "https://t.me/goa_trader"

USER_FILE = "users.json"
REPLY_FILE = "replies.json"

REACTIONS = [
    "🔥", "❤️", "😍", "👍", "🥰",
    "🎉", "👏", "💯", "🚀", "😎",
    "🤩", "😁", "🙏", "💖", "⚡",
    "🌟", "💪", "🥳", "✨", "👌",
    "❤️‍🔥", "🙌", "💎", "🫶", "😇"
]

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# ==================================
# JSON DATABASE
# ==================================

def load_json(filename, default):
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


users = load_json(USER_FILE, [])
REPLIES = load_json(REPLY_FILE, {
    "JOIN": f"हमारे Telegram Channel को Join करें:\n{CHANNEL_LINK}",
    "HELP": "आपकी सहायता के लिए हमसे संपर्क करें।",
    "INFO": "हमारे Channel में आपका स्वागत है!",
    "PAYMENT": "Payment की जानकारी के लिए Admin से संपर्क करें।",
    "CONTACT": "Admin से संपर्क करें।",
    "HELLO": "BATAO KYA CHAHIYE",
})

# ==================================
# USER MANAGEMENT
# ==================================

def save_user(user_id):
    if user_id not in users:
        users.append(user_id)
        save_json(USER_FILE, users)


def is_admin(user_id):
    return user_id in ADMIN_IDS


# ==================================
# START COMMAND
# ==================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user.id)

    await update.message.reply_text(
        f"Welcome! 🤖 {user.first_name}\n\n"
        "हमारे Smart Reply Assistant में आपका स्वागत है!\n\n"
        "JOIN - Channel Join करें\n"
        "HELP - सहायता लें\n"
        "INFO - जानकारी लें\n"
        "PAYMENT - Payment जानकारी\n"
        "CONTACT - Admin से संपर्क करें\n\n"
        "अपना मैसेज लिखें। ❤️"
    )


# ==================================
# HELP COMMAND
# ==================================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 BOT COMMANDS\n\n"
        "/start - Start Bot\n"
        "/help - Help\n"
        "/join - Join Channel\n"
        "/info - Channel Information\n"
        "/payment - Payment Details\n"
        "/contact - Contact Admin\n"
        "/myid - Your Telegram ID\n\n"
        "Admin Commands:\n"
        "/stats - User Statistics\n"
        "/broadcast MESSAGE - Send Announcement\n"
        "/setreply KEY | MESSAGE - Add Reply\n"
        "/delreply KEY - Delete Reply"
    )


# ==================================
# BASIC COMMANDS
# ==================================

async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"❤️ हमारे Telegram Channel को Join करें:\n{CHANNEL_LINK}"
    )


async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "हमारे Channel में आपका स्वागत है! 👑\n"
        "Latest Updates के लिए जुड़े रहें।"
    )


async def payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Payment की जानकारी के लिए Admin से संपर्क करें।"
    )


async def contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "सहायता के लिए Admin से संपर्क करें। ❤️"
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"आपकी Telegram ID: {update.effective_user.id}"
    )


# ==================================
# AUTO REPLY SYSTEM
# ==================================

async def auto_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.effective_user:
        return

    if update.effective_user.is_bot:
        return

    save_user(update.effective_user.id)

    message = update.message.text.strip().upper()

    reply = REPLIES.get(
        message,
        "आपका संदेश मिल गया है! 🤖\n"
        "सहायता के लिए HELP लिखें। ❤️"
    )

    await update.message.reply_text(reply)


# ==================================
# CHANNEL AUTO REACTION
# ==================================

async def auto_react(update: Update, context: ContextTypes.DEFAULT_TYPE):
    post = update.channel_post

    if not post:
        return

    emoji = random.choice(REACTIONS)

    try:
        await context.bot.set_message_reaction(
            chat_id=post.chat_id,
            message_id=post.message_id,
            reaction=[ReactionTypeEmoji(emoji=emoji)]
        )

        logging.info(
            "Reaction %s added to channel post %s",
            emoji, post.message_id
        )

    except TelegramError as error:
        logging.error("Reaction failed: %s", error)


# ==================================
# NEW MEMBER WELCOME
# ==================================

async def welcome_member(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    for member in update.message.new_chat_members:
        await update.message.reply_text(
            f"Welcome {member.first_name}! 🎉\n"
            "हमारे Group में आपका स्वागत है। ❤️"
        )


# ==================================
# ADMIN PANEL
# ==================================

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("Access Denied! ❌")
        return

    await update.message.reply_text(
        f"👑 ADMIN STATISTICS\n\n"
        f"Total Bot Users: {len(users)}\n"
        f"Total Reply Keywords: {len(REPLIES)}\n"
        f"Reaction Options: {len(REACTIONS)}"
    )


async def broadcast(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("Access Denied! ❌")
        return

    message = " ".join(context.args)

    if not message:
        await update.message.reply_text(
            "Usage: /broadcast Your Message"
        )
        return

    sent = 0
    failed = 0

    for user_id in users:
        try:
            await context.bot.send_message(
                chat_id=user_id,
                text=message
            )
            sent += 1

        except TelegramError:
            failed += 1

    await update.message.reply_text(
        f"📢 Broadcast Finished!\n\n"
        f"Sent: {sent}\n"
        f"Failed: {failed}"
    )


# ==================================
# CUSTOM REPLY MANAGEMENT
# ==================================

async def setreply(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("Access Denied! ❌")
        return

    data = " ".join(context.args)

    if "|" not in data:
        await update.message.reply_text(
            "Example:\n/setreply HELLO | नमस्ते! ❤️"
        )
        return

    key, reply = data.split("|", 1)

    key = key.strip().upper()
    reply = reply.strip()

    if not key or not reply:
        await update.message.reply_text("Invalid keyword or reply.")
        return

    REPLIES[key] = reply
    save_json(REPLY_FILE, REPLIES)

    await update.message.reply_text(
        f"✅ New Reply Added!\nKeyword: {key}"
    )


async def delreply(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("Access Denied! ❌")
        return

    if not context.args:
        await update.message.reply_text(
            "Example: /delreply HELLO"
        )
        return

    key = context.args[0].upper()

    if key in REPLIES:
        del REPLIES[key]
        save_json(REPLY_FILE, REPLIES)
        await update.message.reply_text("Reply Deleted! ✅")
    else:
        await update.message.reply_text("Keyword Not Found! ❌")


# ==================================
# MAIN BOT
# ==================================

def main():
    if not TOKEN:
        raise ValueError(
            "BOT_TOKEN missing. Set your environment variable first."
        )

    app = ApplicationBuilder().token(TOKEN).build()

    # User Commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("join", join))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(CommandHandler("payment", payment))
    app.add_handler(CommandHandler("contact", contact))
    app.add_handler(CommandHandler("myid", myid))

    # Admin Commands
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("setreply", setreply))
    app.add_handler(CommandHandler("delreply", delreply))

    # Auto Reply
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND & ~filters.ChatType.CHANNEL,
            auto_reply
        )
    )

    # Channel Auto Reaction
    app.add_handler(
        MessageHandler(filters.ChatType.CHANNEL, auto_react)
    )

    # Group Welcome
    app.add_handler(
        MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_member)
    )

    print("Smart Reply Assistant is running... 🤖")
    app.run_polling()


if __name__ == "__main__":
    main()