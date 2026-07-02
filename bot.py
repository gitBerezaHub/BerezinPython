import os

import requests
import telebot
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

BOT_TOKEN = os.environ["BOT_TOKEN"]
SERVER_URL = "http://127.0.0.1:5000"

bot = telebot.TeleBot(BOT_TOKEN)


def _control_keyboard():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("⬆️", callback_data="up"))
    markup.row(
        InlineKeyboardButton("⬅️", callback_data="left"),
        InlineKeyboardButton("⬇️", callback_data="down"),
        InlineKeyboardButton("➡️", callback_data="right"),
    )
    return markup


@bot.message_handler(commands=["join"])
def handle_join(message):
    username = message.from_user.username or message.from_user.first_name
    requests.post(f"{SERVER_URL}/api/join", json={"username": username}, timeout=3)
    bot.send_message(
        message.chat.id,
        f"Welcome, @{username}! Use the buttons to move your cat:",
        reply_markup=_control_keyboard(),
    )


@bot.callback_query_handler(
    func=lambda call: call.data in ("up", "down", "left", "right")
)
def handle_move(call):
    username = call.from_user.username or call.from_user.first_name
    requests.post(
        f"{SERVER_URL}/api/move",
        json={"username": username, "direction": call.data},
        timeout=3,
    )
    bot.answer_callback_query(call.id)


if __name__ == "__main__":
    print("Start")
    bot.polling()
    print("Exit")
