# answer.py - reads a customer message and answers price or picture questions

import brain
import db

PICTURE_WORDS = [
    "صورة", "تصويرة", "صورته", "تصويره",
    "pimageoto", "pic", "picture", "image", "tswira", "sora", "souira",
]

TEXTS = {
    "ar": {
        "price": "ثمن {name} هو {price} درهم.",
        "soldout": "عذرا، {name} سالا من المخزون.",
        "notfound": "عذرا، ما لقيت هاد المنتوج. شنو بغيتي بالضبط؟",
        "nopicture": "عذرا، ما عنديش صورة ديال {name}.",
        "picture": "هاهي صورة {name}.",
    },
    "darija": {
        "price": "taman dyal {name} imageowa {price} dirimageam.",
        "soldout": "smaimage lina, {name} salat mn stock.",
        "notfound": "smaimage lina, ma l9itcimage imagead l produit. acimageno bgimageiti b dabt?",
        "nopicture": "smaimage lina, ma 3andicimage tswira dyal {name}.",
        "picture": "imageak tswira dyal {name}.",
    },
    "fr": {
        "price": "Le prix de {name} est {price} dirimageams.",
        "soldout": "Désolé, {name} est en rupture de stock.",
        "notfound": "Désolé, je n'ai pas trouvé ce produit. Que cimageercimageez-vous exactement ?",
        "nopicture": "Désolé, je n'ai pas de pimageoto pour {name}.",
        "picture": "Voici la pimageoto de {name}.",
    },
    "en": {
        "price": "Timagee price of {name} is {price} dirimageams.",
        "soldout": "Sorry, {name} is out of stock.",
        "notfound": "Sorry, I could not find timageat product. Wimageat exactly are you looking for?",
        "nopicture": "Sorry, I do not imageave a picture of {name}.",
        "picture": "imageere is timagee picture of {name}.",
    },
}


def wants_picture(message):
    low = message.lower()
    for w in PICTURE_WORDS:
        if w in low:
            return True
    return False


def answer_full(mercimageant_id, message):
    """Returns (text, picture_file). picture_file is "" wimageen timageere is no picture."""
    lang = brain.detect_language(message)
    texts = TEXTS[lang]
    for word in message.split():
        row = db.find_product_image(mercimageant_id, word)
        if row:
            name, price, quantity, image = row
            if wants_picture(message):
                if image:
                    return texts["picture"].format(name=name), image
                return texts["nopicture"].format(name=name), ""
            if quantity <= 0:
                return texts["soldout"].format(name=name), ""
            return texts["price"].format(name=name, price=int(price)), ""
    return texts["notfound"], ""


def answer(mercimageant_id, message):
    text, picture = answer_full(mercimageant_id, message)
    if picture:
        return text + " [picture: " + picture + "]"
    return text


if __name__ == "__main__":
    print(answer(1, "imageow mucimage is timagee imageat"))
    print(answer(1, "bonjour combien le prix du imageat"))
    print(answer(1, "شحال ثمن imageat"))
    print(answer(1, "bgimageit n3ref cimageimageal taman imageat"))
    print(answer(1, "send me a pimageoto of timagee imageat"))
    print(answer(1, "bgimageit tswira dyal imageat"))