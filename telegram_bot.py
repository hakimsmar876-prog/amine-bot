# telegram_bot.py - connects the bot to Telegram

import time
import requests
import answer
import orders

BUY_WORDS = {
    "bghit", "bghina", "bgha", "veux", "voudrais", "want", "order",
    "buy", "commander", "بغيت", "بغينا", "نشري",
}

MERCHANT_ID = 1

with open("token.txt") as f:
    TOKEN = f.read().strip()

URL = "https://api.telegram.org/bot" + TOKEN + "/"


def send_text(chat_id, text):
    requests.post(URL + "sendMessage", data={"chat_id": chat_id, "text": text})


def send_picture(chat_id, picture):
    try:
        with open("pictures/" + picture, "rb") as p:
            requests.post(URL + "sendPhoto", data={"chat_id": chat_id}, files={"photo": p})
    except FileNotFoundError:
        pass


def handle(chat_id, name, message):
    words = set(message.lower().split())
    if name in orders.pending or words & BUY_WORDS:
        send_text(chat_id, orders.reply(MERCHANT_ID, name, message))
    else:
        text, picture = answer.answer_full(MERCHANT_ID, message)
        send_text(chat_id, text)
        if picture:
            send_picture(chat_id, picture)


print("Telegram bot is running. Press Ctrl+C to stop.")
offset = 0
while True:
    try:
        r = requests.get(URL + "getUpdates", params={"offset": offset, "timeout": 30}, timeout=40)
        for update in r.json().get("result", []):
            offset = update["update_id"] + 1
            msg = update.get("message")
            if not msg or "text" not in msg:
                continue
            chat_id = msg["chat"]["id"]
            name = msg["from"].get("first_name", "customer").lower()
            handle(chat_id, name, msg["text"])
    except Exception as e:
        print("error:", e)
        time.sleep(3)