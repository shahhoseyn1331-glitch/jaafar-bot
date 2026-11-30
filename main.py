import os
import threading
from flask import Flask
import telebot
from telebot import types

TOKEN = os.environ["BOT_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"])

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

@app.route("/")
def home():
    return "Jaafar Bot is running!"

@bot.message_handler(commands=["start"])
def start(message):
    keyboard = types.InlineKeyboardMarkup()
    button = types.InlineKeyboardButton(
        "تأیید و ارسال درخواست",
        callback_data="submit"
    )
    keyboard.add(button)

    bot.send_message(
        message.chat.id,
        "سلام! برای ثبت درخواست، دکمه زیر رو بزن.",
        reply_markup=keyboard
    )

@bot.callback_query_handler(func=lambda call: call.data == "submit")
def submit(call):
    user = call.from_user

    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(
        types.InlineKeyboardButton(
            "تأیید بن توسط مدیر",
            callback_data=f"ban_{user.id}"
        ),
        types.InlineKeyboardButton(
            "رد درخواست",
            callback_data=f"reject_{user.id}"
        )
    )

    bot.send_message(
        GROUP_ID,
        f"درخواست بررسی از طرف کاربر:\n"
        f"نام: {user.first_name}\n"
        f"آیدی عددی: {user.id}",
        reply_markup=keyboard
    )

    bot.answer_callback_query(call.id, "درخواست ارسال شد.")
    bot.send_message(
        call.message.chat.id,
        "درخواستت برای بررسی مدیر گروه ارسال شد ❤️"
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith(("ban_", "reject_")))
def moderate(call):
    member = bot.get_chat_member(GROUP_ID, call.from_user.id)

    if member.status not in ["administrator", "creator"]:
        bot.answer_callback_query(
            call.id,
            "فقط مدیران گروه اجازه این کار رو دارن.",
            show_alert=True
        )
        return

    action, user_id = call.data.split("_")
    user_id = int(user_id)

    if action == "ban":
        try:
            bot.ban_chat_member(GROUP_ID, user_id)
            bot.edit_message_text(
                "درخواست تأیید شد و کاربر بن شد.",
                call.message.chat.id,
                call.message.message_id
            )
        except Exception as e:
            bot.answer_callback_query(call.id, "خطا در بن کردن کاربر.")
    else:
        bot.edit_message_text(
            "درخواست رد شد.",
            call.message.chat.id,
            call.message.message_id
        )

    bot.answer_callback_query(call.id)

def run_bot():
    bot.infinity_polling(skip_pending=True)

threading.Thread(target=run_bot, daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))