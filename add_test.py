# shop.py - merchant page: add products with pictures, see products, set delivery fee

import os
from flask import Flask, request, redirect, send_from_directory
import db

app = Flask(__name__)

MERCHANT_ID = 1
PICTURES_FOLDER = "pictures"

if not os.path.exists(PICTURES_FOLDER):
    os.makedirs(PICTURES_FOLDER)

PAGE = """
<html>
<head><meta charset="utf-8"><title>My products</title></head>
<body style="font-family: Arial; max-width: 500px; margin: 30px auto;">
<h2>My products</h2>
<ul>{items}</ul>
<h3>Add a product</h3>
<form method="post" action="/add" enctype="multipart/form-data">
  <p>Name: <input name="name" required></p>
  <p>Price (MAD): <input name="price" type="number" step="0.01" required></p>
  <p>Quantity: <input name="quantity" type="number" required></p>
  <p>Picture: <input name="picture" type="file" accept="image/*"></p>
  <p><button type="submit">Add</button></p>
</form>
<h3>Delivery fee</h3>
<form method="post" action="/fee">
  <p>Fee (MAD): <input name="fee" type="number" step="0.01" value="{fee}" required></p>
  <p><button type="submit">Save</button></p>
</form>
</body>
</html>
"""


@app.route("/")
def home():
    items = ""
    for p in db.get_products(MERCHANT_ID):
        name, price, quantity, picture = p[1], p[2], p[3], p[4]
        line = name + " - " + str(int(price)) + " MAD - stock: " + str(quantity)
        if picture:
            line += '<br><img src="/pictures/' + picture + '" width="120">'
        items += "<li>" + line + "</li>"
    fee = int(db.get_delivery_fee(MERCHANT_ID))
    return PAGE.format(items=items, fee=fee)


@app.route("/pictures/<filename>")
def picture_file(filename):
    return send_from_directory(PICTURES_FOLDER, filename)


@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"].strip()
    price = float(request.form["price"])
    quantity = int(request.form["quantity"])
    picture_name = ""
    file = request.files.get("picture")
    if file and file.filename:
        ext = os.path.splitext(file.filename)[1].lower()
        picture_name = name.replace(" ", "_") + ext
        file.save(os.path.join(PICTURES_FOLDER, picture_name))
    if name:
        db.add_product(MERCHANT_ID, name, price, quantity, picture_name)
    return redirect("/")


@app.route("/fee", methods=["POST"])
def fee():
    db.set_delivery_fee(MERCHANT_ID, float(request.form["fee"]))
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)