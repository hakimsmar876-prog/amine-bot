# chat.py - talk to the bot like a customer

import answer
import orders

BUY_WORDS = {
    "bghit", "bghina", "bgha", "veux", "voudrais", "want", "order",
    "buy", "commander", "بغيت", "بغينا", "نشري",
}

print("Amine Bot - type a message. Type q to quit.")
customer = input("Your name: ").strip() or "customer"

while True:
    message = input("You: ")
    if message.strip().lower() == "q":
        break
    words = set(message.lower().split())
    if customer in orders.pending or words & BUY_WORDS:
        print("Bot:", orders.reply(1, customer, message))
    else:
        text, picture = answer.answer_full(1, message)
        print("Bot:", text)
        if picture:
            print("Bot sends picture: pictures/" + picture)