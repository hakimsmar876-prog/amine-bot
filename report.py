# report.py - sales report for one merchant

import db


def total_report(merchant_id):
    conn = db.connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT COUNT(*), COALESCE(SUM(total), 0) FROM orders "
        "WHERE merchant_id = ? AND status = 'confirmed'",
        (merchant_id,),
    )
    count, money = cur.fetchone()
    cur.execute(
        "SELECT product_name, SUM(quantity) AS sold FROM orders "
        "WHERE merchant_id = ? AND status = 'confirmed' "
        "GROUP BY product_name ORDER BY sold DESC LIMIT 1",
        (merchant_id,),
    )
    best = cur.fetchone()
    conn.close()
    print("Orders:", count)
    print("Total sales:", int(money), "MAD")
    if best:
        print("Best seller:", best[0], "(", best[1], "sold )")


def customers_report(merchant_id):
    conn = db.connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT customer, COUNT(*), SUM(total) FROM orders "
        "WHERE merchant_id = ? AND status = 'confirmed' "
        "GROUP BY customer ORDER BY SUM(total) DESC",
        (merchant_id,),
    )
    rows = cur.fetchall()
    conn.close()
    print("Customers:")
    for customer, count, money in rows:
        print("-", customer, ":", count, "orders,", int(money), "MAD")


def one_customer(merchant_id, customer):
    conn = db.connect()
    cur = conn.cursor()
    cur.execute(
        "SELECT product_name, quantity, total FROM orders "
        "WHERE merchant_id = ? AND customer = ? AND status = 'confirmed'",
        (merchant_id, customer),
    )
    rows = cur.fetchall()
    conn.close()
    print("Customer:", customer)
    paid = 0
    for name, qty, total in rows:
        print("-", qty, "x", name, "=", int(total), "MAD")
        paid += total
    print("Total paid:", int(paid), "MAD")


if __name__ == "__main__":
    total_report(1)
    print()
    customers_report(1)
    print()
    name = input("Customer name (or press Enter to skip): ").strip()
    if name:
        one_customer(1, name)