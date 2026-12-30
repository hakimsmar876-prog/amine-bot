import sqlite3

DB_NAME = "amine.db"


def connect():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = connect()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS merchants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        merchant_id INTEGER,
        name TEXT,
        price REAL,
        quantity INTEGER,
        image TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        merchant_id INTEGER,
        product_name TEXT,
        quantity INTEGER,
        total REAL,
        customer TEXT,
        status TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS settings (
        merchant_id INTEGER,
        key TEXT,
        value TEXT)""")
    conn.commit()
    conn.close()


def add_merchant(name):
    conn = connect()
    c = conn.cursor()
    c.execute("INSERT INTO merchants (name) VALUES (?)", (name,))
    conn.commit()
    merchant_id = c.lastrowid
    conn.close()
    return merchant_id


def add_product(merchant_id, name, price, quantity, image=""):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "INSERT INTO products (merchant_id, name, price, quantity, image) VALUES (?, ?, ?, ?, ?)",
        (merchant_id, name, price, quantity, image))
    conn.commit()
    conn.close()


def get_products(merchant_id):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "SELECT id, name, price, quantity, image FROM products WHERE merchant_id = ?",
        (merchant_id,))
    rows = c.fetchall()
    conn.close()
    return rows


def find_product(merchant_id, text):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "SELECT name, price, quantity FROM products WHERE merchant_id = ? AND name LIKE ?",
        (merchant_id, "%" + text + "%"))
    row = c.fetchone()
    conn.close()
    return row


def find_product_image(merchant_id, text):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "SELECT name, price, quantity, image FROM products WHERE merchant_id = ? AND name LIKE ?",
        (merchant_id, "%" + text + "%"))
    row = c.fetchone()
    conn.close()
    return row


def remove_stock(merchant_id, name, amount):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "UPDATE products SET quantity = quantity - ? WHERE merchant_id = ? AND name = ? AND quantity >= ?",
        (amount, merchant_id, name, amount))
    conn.commit()
    ok = c.rowcount > 0
    conn.close()
    return ok


def create_order(merchant_id, product_name, quantity, total, customer):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "INSERT INTO orders (merchant_id, product_name, quantity, total, customer, status) VALUES (?, ?, ?, ?, ?, ?)",
        (merchant_id, product_name, quantity, total, customer, "confirmed"))
    conn.commit()
    order_id = c.lastrowid
    conn.close()
    return order_id


def get_orders(merchant_id):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "SELECT id, product_name, quantity, total, customer, status FROM orders WHERE merchant_id = ?",
        (merchant_id,))
    rows = c.fetchall()
    conn.close()
    return rows


def set_delivery_fee(merchant_id, fee):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "DELETE FROM settings WHERE merchant_id = ? AND key = 'delivery_fee'",
        (merchant_id,))
    c.execute(
        "INSERT INTO settings (merchant_id, key, value) VALUES (?, 'delivery_fee', ?)",
        (merchant_id, str(fee)))
    conn.commit()
    conn.close()


def get_delivery_fee(merchant_id):
    conn = connect()
    c = conn.cursor()
    c.execute(
        "SELECT value FROM settings WHERE merchant_id = ? AND key = 'delivery_fee'",
        (merchant_id,))
    row = c.fetchone()
    conn.close()
    if row:
        return float(row[0])
    return 30.0

def set_setting(merchant_id, key, value):
    conn = connect()
    c = conn.cursor()
    c.execute("DELETE FROM settings WHERE merchant_id = ? AND key = ?", (merchant_id, key))
    c.execute("INSERT INTO settings (merchant_id, key, value) VALUES (?, ?, ?)", (merchant_id, key, str(value)))
    conn.commit()
    conn.close()


def get_setting(merchant_id, key, default=""):
    conn = connect()
    c = conn.cursor()
    c.execute("SELECT value FROM settings WHERE merchant_id = ? AND key = ?", (merchant_id, key))
    row = c.fetchone()
    conn.close()
    if row:
        return row[0]
    return default
create_tables()