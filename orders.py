
# orders.py - takes a customer order, asks for confirmation, then delivery or pickup

import brain
import db
import invoices

TEXTS = {
    "ar": {
        "howmany": "شحال بغيتي من {name}؟",
        "confirm": "{qty} × {name} = {total} درهم. واش تأكد الطلب؟ (نعم / لا)",
        "delivery": "واش بغيتي التوصيل ولا غادي تجي تاخد الطلب؟ (توصيل / استلام)",
        "done": "تم تسجيل طلبك. شكرا!",
        "cancel": "واخا، تلغى الطلب.",
        "nostock": "عذرا، ما بقاوش غير {left} من {name}.",
        "notfound": "عذرا، ما لقيت هاد المنتوج.",
    },
    "darija": {
        "howmany": "shhal bghiti mn {name}?",
        "confirm": "{qty} x {name} = {total} dirham. wach t2akkad talab? (iyeh / la)",
        "delivery": "wach bghiti tawsil wla ghadi tji takhod talab? (tawsil / istilam)",
        "done": "talabek tsajjel. shukran!",
        "cancel": "wakha, talab tlgha.",
        "nostock": "smah lina, ma b9aw ghir {left} mn {name}.",
        "notfound": "smah lina, ma l9itch had l produit.",
    },
    "fr": {
        "howmany": "Combien de {name} voulez-vous ?",
        "confirm": "{qty} x {name} = {total} dirhams. Confirmez-vous la commande ? (oui / non)",
        "delivery": "Voulez-vous la livraison ou vous venez le chercher ? (livraison / retrait)",
        "done": "Votre commande est enregistrée. Merci !",
        "cancel": "D'accord, commande annulée.",
        "nostock": "Désolé, il ne reste que {left} {name}.",
        "notfound": "Désolé, je n'ai pas trouvé ce produit.",
    },
    "en": {
        "howmany": "How many {name} would you like?",
        "confirm": "{qty} x {name} = {total} dirhams. Do you confirm the order? (yes / no)",
        "delivery": "Do you want delivery or will you pick it up? (delivery / pickup)",
        "done": "Your order is saved. Thank you!",
        "cancel": "Okay, order cancelled.",
        "nostock": "Sorry, only {left} {name} left.",
        "notfound": "Sorry, I could not find that product.",
    },
}

YES_WORDS = {"yes", "y", "oui", "iyeh", "iyyeh", "ah", "wakha", "نعم", "ايه", "إيه", "واخا"}
NO_WORDS = {"no", "n", "non", "la", "لا"}
DELIVERY_WORDS = {"delivery", "livraison", "tawsil", "توصيل", "twsil", "delivrer"}
PICKUP_WORDS = {"pickup", "retrait", "istilam", "استلام", "ana ntl9ah", "nji"}

# remembers each customer's order while waiting (in memory only)
pending = {}


def find_quantity(message):
    for word in message.split():
        if word.isdigit():
            return int(word)
    return None


def start_order(merchant_id, customer, message):
    lang = brain.detect_language(message)
    texts = TEXTS[lang]
    for word in message.split():
        if word.isdigit():
            continue
        row = db.find_product(merchant_id, word)
        if row:
            name, price, quantity = row
            qty = find_quantity(message)
            if qty is None:
                pending[customer] = {"step": "qty", "name": name, "price": price, "lang": lang}
                return texts["howmany"].format(name=name)
            return ask_confirm(merchant_id, customer, name, price, qty, lang)
    return texts["notfound"]


def ask_confirm(merchant_id, customer, name, price, qty, lang):
    texts = TEXTS[lang]
    row = db.find_product(merchant_id, name)
    left = row[2]
    if qty > left:
        return texts["nostock"].format(left=left, name=name)
    total = int(price * qty)
    pending[customer] = {"step": "confirm", "name": name, "price": price, "qty": qty, "total": total, "lang": lang}
    return texts["confirm"].format(qty=qty, name=name, total=total)


def official_extra(merchant_id, order_id, delivery):
    if db.get_setting(merchant_id, "official_on", "0") != "1":
        return ""
    shop = db.get_setting(merchant_id, "shop_name", "My Shop")
    tax = float(db.get_setting(merchant_id, "tax_percent", "20"))
    return "\n\n" + invoices.make_official_invoice(order_id, shop, tax, delivery)


def save_order(merchant_id, customer, order, delivery):
    lang = order["lang"]
    texts = TEXTS[lang]
    ok = db.remove_stock(merchant_id, order["name"], order["qty"])
    if not ok:
        del pending[customer]
        return texts["nostock"].format(left=0, name=order["name"])
    order_id = db.create_order(merchant_id, order["name"], order["qty"], order["total"], customer)
    del pending[customer]
    return texts["done"] + "\n\n" + invoices.make_invoice(order_id, delivery) + official_extra(merchant_id, order_id, delivery)


def reply(merchant_id, customer, message):
    order = pending.get(customer)
    if order is None:
        return start_order(merchant_id, customer, message)
    lang = order["lang"]
    texts = TEXTS[lang]
    text = message.strip().lower()
    if order["step"] == "qty":
        qty = find_quantity(message)
        if qty is None:
            return texts["howmany"].format(name=order["name"])
        return ask_confirm(merchant_id, customer, order["name"], order["price"], qty, lang)
    if order["step"] == "confirm":
        if text in YES_WORDS:
            order["step"] = "delivery"
            return texts["delivery"]
        if text in NO_WORDS:
            del pending[customer]
            return texts["cancel"]
        return texts["confirm"].format(qty=order["qty"], name=order["name"], total=order["total"])
    if order["step"] == "delivery":
        if text in DELIVERY_WORDS:
            return save_order(merchant_id, customer, order, True)
        if text in PICKUP_WORDS:
            return save_order(merchant_id, customer, order, False)
        return texts["delivery"]
    return texts["confirm"].format(qty=order["qty"], name=order["name"], total=order["total"])


if __name__ == "__main__":
    print(reply(1, "hakim", "bghit 2 Test Phone"))
    print(reply(1, "hakim", "yes"))
    print(reply(1, "hakim", "pickup"))