# brain.py - detects the language of a message: ar, fr, darija or en

FRENCH_WORDS = {
    "bonjour", "salut", "merci", "prix", "combien", "je", "veux", "voudrais",
    "quel", "quelle", "est", "le", "la", "les", "un", "une", "des", "pour",
    "avec", "vous", "avez", "livraison", "commande", "produit", "svp", "s'il",
    "oui", "non", "ou", "et", "quand", "comment", "disponible", "cher",
}
DARIJA_WORDS = {
    "chhal", "shhal", "chal", "taman", "thaman", "ghali", "rkhis",
    "bghit", "bghina", "bgha", "wach", "wash", "kayn", "kayna",
    "mzyan", "mezyan", "safi", "shukran", "choukran", "salam", "slm",
    "fin", "kifach", "imta", "3afak", "afak", "walo", "hna", "daba",
}


def has_arabic(text):
    for ch in text:
        if "\u0600" <= ch <= "\u06FF":
            return True
    return False


def detect_language(text):
    if has_arabic(text):
        return "ar"
    words = text.lower().replace("'", " ").split()
    darija_count = 0
    french_count = 0
    for w in words:
        if w in DARIJA_WORDS:
            darija_count += 1
        if w in FRENCH_WORDS:
            french_count += 1
    if darija_count > french_count:
        return "darija"
    if french_count >= 1:
        return "fr"
    return "en"


if __name__ == "__main__":
    print(detect_language("مرحبا بغيت نعرف الثمن"))
    print(detect_language("bonjour combien le prix"))
    print(detect_language("hello how much is it"))
    print(detect_language("bghit n3ref chhal taman"))