# invoices.py - builds a simple invoice text, and an optional official invoice

import db


def get_order(order_id):
    conn = db.connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT o.id, m.name, o.customer, o.product_name, "
        "o.quantity, o.total, o.merchant_id FROM orders o "
        "JOIN merchants m ON m.id = o.merchant_id "
        "WHERE o.id = ?",
        (order_id,),
    )
    row = cur.fetchone()
    conn.close()
    return row


def make_invoice(order_id, delivery=True):
    row = get_order(order_id)
    if row is None:
        return None
    oid, merchant, customer, product, qty, total, merchant_id = row
    if delivery:
        delivery_fee = db.get_delivery_fee(merchant_id)
        delivery_text = str(delivery_fee) + " MAD"
    else:
        delivery_fee = 0
        delivery_text = "Pickup - free"
    final_total = int(total) + delivery_fee
    lines = [
        "INVOICE No. " + str(oid),
        "Merchant: " + merchant,
        "Customer: " + customer,
        "Product: " + product,
        "Quantity: " + str(qty),
        "Products: " + str(int(total)) + " MAD",
        "Delivery: " + delivery_text,
        "Total: " + str(final_total) + " MAD",
    ]
    return "\n".join(lines)


def make_official_invoice(order_id, shop_name, tax_percent, delivery=True):
    row = get_order(order_id)
    if row is None:
        return None
    oid, merchant, customer, product, qty, total, merchant_id = row
    if delivery:
        delivery_fee = db.get_delivery_fee(merchant_id)
    else:
        delivery_fee = 0
    final_total = float(total) + delivery_fee
    before_tax = final_total / (1 + tax_percent / 100.0)
    tax_amount = final_total - before_tax
    lines = [
        "OFFICIAL INVOICE No. " + str(oid),
        "Shop: " + shop_name,
        "Customer: " + customer,
        "Product: " + product,
        "Quantity: " + str(qty),
        "Delivery: " + str(int(delivery_fee)) + " MAD",
        "Total before tax: " + str(round(before_tax, 2)) + " MAD",
        "Tax (" + str(tax_percent) + "%): " + str(round(tax_amount, 2)) + " MAD",
        "Total with tax: " + str(round(final_total, 2)) + " MAD",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    print(make_invoice(1))
    print()
    print(make_invoice(1, delivery=False))
    print()
    print(make_official_invoice(1, "My Shop", 20))