# shop.py - merchant page: products with pictures, delivery fee and official invoice

import os
from flask import Flask, request, send_from_directory
import db

app = Flask(__name__)

MERCHANT_ID = 1
IMAGES_DIR = "images"
os.makedirs(IMAGES_DIR, exist_ok=True)

PAGE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Amine Bot - Products</title>
<style>
  body { font-family: Arial, sans-serif; max-width: 500px; margin: 30px auto; padding: 0 15px; }
  input, select, button { width: 100%; padding: 10px; margin: 6px 0; font-size: 16px; box-sizing: border-box; }
  button { background: #1a73e8; color: white; border: none; border-radius: 6px; }
  table { width: 100%; border-collapse: collapse; margin-top: 20px; }
  td, th { border: 1px solid #ccc; padding: 8px; text-align: center; }
  img { max-width: 60px; max-height: 60px; }
  .msg { background: #e6f4ea; padding: 10px; border-radius: 6px; }
  .box { background: #f4f4f4; padding: 10px 15px; border-radius: 6px; margin-bottom: 20px; }
</style>
</head>
<body>
{message}

<div class="box">
<h2>مصاريف التوصيل</h2>
<form method="post">
  <input type="hidden" name="action" value="fee">
  <input name="fee" type="number" value="{fee}" required>
  <button type="submit">احفظ مصاريف التوصيل</button>
</form>
</div>

<div class="box">
<h2>الفاتورة الرسمية</h2>
<form method="post">
  <input type="hidden" name="action" value="official">
  <select name="official_on">
    <option value="0" {sel0}>ما بغيتهاش</option>
    <option value="1" {sel1}>بغيتها</option>
  </select>
  <input name="shop_name" placeholder="سمية المحل" value="{shop_name}">
  <input name="tax_percent" type="number" step="0.01" placeholder="نسبة الضريبة %" value="{tax_percent}">
  <button type="submit">احفظ الفاتورة الرسمية</button>
</form>
</div>

<h2>إضافة منتوج</h2>
<form method="post" enctype="multipart/form-data">
  <input type="hidden" name="action" value="product">
  <input name="name" placeholder="سمية المنتوج" required>
  <input name="price" type="number" step="0.01" placeholder="الثمن بالدرهم" required>
  <input name="quantity" type="number" placeholder="الكمية" required>
  <input name="image" type="file" accept="image/*">
  <button type="submit">زيد المنتوج</button>
</form>

<h2>المنتوجات</h2>
<table>
<tr><th>الصورة</th><th>المنتوج</th><th>الثمن</th><th>الكمية</th></tr>
{rows}
</table>
</body>
</html>
"""


def all_products():
    conn = db.connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT name, price, quantity, image FROM products WHERE merchant_id = ?",
        (MERCHANT_ID,),
    )
    rows = cur.fetchall()
    conn.close()
    return rows


@app.route("/images/<filename>")
def show_image(filename):
    return send_from_directory(IMAGES_DIR, filename)


@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    if request.method == "POST":
        action = request.form["action"]
        if action == "fee":
            fee = int(request.form["fee"])
            db.set_delivery_fee(MERCHANT_ID, fee)
            message = '<p class="msg">تحفظات مصاريف التوصيل: ' + str(fee) + " درهم</p>"
        elif action == "official":
            db.set_setting(MERCHANT_ID, "official_on", request.form["official_on"])
            db.set_setting(MERCHANT_ID, "shop_name", request.form["shop_name"].strip())
            tax = request.form["tax_percent"].strip() or "0"
            db.set_setting(MERCHANT_ID, "tax_percent", tax)
            message = '<p class="msg">تحفظات الفاتورة الرسمية</p>'
        else:
            name = request.form["name"].strip()
            price = float(request.form["price"])
            quantity = int(request.form["quantity"])
            image_name = None
            file = request.files.get("image")
            if file and file.filename:
                extension = os.path.splitext(file.filename)[1].lower()
                image_name = "m" + str(MERCHANT_ID) + "_" + name.replace(" ", "_") + extension
                file.save(os.path.join(IMAGES_DIR, image_name))
            db.add_product(MERCHANT_ID, name, price, quantity, image_name)
            message = '<p class="msg">تزاد المنتوج: ' + name + "</p>"
    rows = ""
    for name, price, quantity, image in all_products():
        if image:
            picture = '<img src="/images/' + image + '">'
        else:
            picture = "-"
        rows += (
            "<tr><td>" + picture + "</td><td>" + name + "</td><td>"
            + str(price) + "</td><td>" + str(quantity) + "</td></tr>"
        )
    fee = db.get_delivery_fee(MERCHANT_ID)
    official_on = db.get_setting(MERCHANT_ID, "official_on", "0")
    shop_name = db.get_setting(MERCHANT_ID, "shop_name", "")
    tax_percent = db.get_setting(MERCHANT_ID, "tax_percent", "")
    page = PAGE.replace("{message}", message).replace("{rows}", rows).replace("{fee}", str(fee))
    page = page.replace("{sel0}", "selected" if official_on != "1" else "")
    page = page.replace("{sel1}", "selected" if official_on == "1" else "")
    page = page.replace("{shop_name}", shop_name).replace("{tax_percent}", tax_percent)
    return page


if __name__ == "__main__":
    db.create_tables()
    app.run(debug=True)