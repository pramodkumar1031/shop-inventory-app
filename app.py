import os
from decimal import Decimal, InvalidOperation
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import mysql.connector
from mysql.connector import Error


app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "shop_user"),
        password=os.getenv("DB_PASSWORD", "ShopPass123!"),
        database=os.getenv("DB_NAME", "shop_inventory"),
    )

def fetch_all(query, params=()):
    conn = get_db()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(query, params)
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()

def fetch_one(query, params=()):
    rows = fetch_all(query, params)
    return rows[0] if rows else None

def execute(query, params=()):
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute(query, params)
        conn.commit()
        return cur.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

@app.template_filter("money")
def money(value):
    return "₹{:,.2f}".format(float(value or 0))

@app.route("/")
def dashboard():
    summary = fetch_one("""
        SELECT
          (SELECT COUNT(*) FROM products) AS product_count,
          (SELECT COALESCE(SUM(quantity),0) FROM products) AS opening_units,
          (SELECT COALESCE(SUM(total_amount),0) FROM transactions WHERE transaction_type='PURCHASE') AS purchase_total,
          (SELECT COALESCE(SUM(total_amount),0) FROM transactions WHERE transaction_type='SALE') AS sales_total,
          (SELECT COUNT(*) FROM transactions) AS transaction_count
    """)
    stock = fetch_all("""
        SELECT p.id, p.name, p.sku, p.unit,
          p.quantity + COALESCE(SUM(CASE
            WHEN t.transaction_type='PURCHASE' THEN t.quantity
            WHEN t.transaction_type='SALE' THEN -t.quantity
            ELSE 0 END),0) AS current_stock,
          p.low_stock_level
        FROM products p
        LEFT JOIN transactions t ON t.product_id=p.id
        GROUP BY p.id, p.name, p.sku, p.unit, p.quantity, p.low_stock_level
        ORDER BY p.name
    """)
    recent = fetch_all("""
        SELECT t.*, p.name AS product_name
        FROM transactions t JOIN products p ON p.id=t.product_id
        ORDER BY t.transaction_date DESC, t.id DESC LIMIT 10
    """)
    return render_template("dashboard.html", summary=summary, stock=stock, recent=recent)

@app.route("/products", methods=["GET", "POST"])
def products():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        sku = request.form.get("sku", "").strip()
        unit = request.form.get("unit", "pcs").strip()
        low = request.form.get("low_stock_level", "5")
        opening = request.form.get("opening_stock", "0")
        try:
            low, opening = Decimal(low), Decimal(opening)
            if not name or low < 0 or opening < 0:
                raise ValueError()
            execute("""INSERT INTO products(name, sku, unit, quantity, low_stock_level)
                       VALUES(%s,%s,%s,%s,%s)""",
                    (name, sku or None, unit, opening, low))
            flash("Product added successfully.", "success")
            return redirect(url_for("products"))
        except Exception:
            flash("Could not add product. Check values and ensure SKU is unique.", "danger")
    items = fetch_all("""
        SELECT p.*,
          p.quantity + COALESCE(SUM(CASE WHEN t.transaction_type='PURCHASE' THEN t.quantity
             WHEN t.transaction_type='SALE' THEN -t.quantity ELSE 0 END),0) AS current_stock
        FROM products p LEFT JOIN transactions t ON t.product_id=p.id
        GROUP BY p.id ORDER BY p.name
    """)
    return render_template("products.html", products=items)

@app.route("/entry", methods=["GET", "POST"])
def entry():
    products_list = fetch_all("SELECT id, name, sku, unit FROM products ORDER BY name")
    if request.method == "POST":
        try:
            product_id = int(request.form["product_id"])
            kind = request.form["transaction_type"]
            qty = Decimal(request.form["quantity"])
            price = Decimal(request.form["unit_price"])
            txn_date = request.form.get("transaction_date") or str(date.today())
            party = request.form.get("party_name", "").strip()
            notes = request.form.get("notes", "").strip()
            if kind not in ("PURCHASE", "SALE") or qty <= 0 or price < 0:
                raise ValueError()
            product = fetch_one("SELECT id FROM products WHERE id=%s", (product_id,))
            if not product:
                raise ValueError()
            if kind == "SALE":
                current = fetch_one("""
                    SELECT p.quantity + COALESCE(SUM(CASE WHEN t.transaction_type='PURCHASE' THEN t.quantity
                    WHEN t.transaction_type='SALE' THEN -t.quantity ELSE 0 END),0) AS stock
                    FROM products p LEFT JOIN transactions t ON t.product_id=p.id
                    WHERE p.id=%s GROUP BY p.id, p.quantity
                """, (product_id,))
                if not current or Decimal(str(current["stock"])) < qty:
                    flash("Sale rejected: available stock is not sufficient.", "danger")
                    return render_template("entry.html", products=products_list, today=str(date.today()))
            total = qty * price
            execute("""INSERT INTO transactions
                (product_id, transaction_type, quantity, unit_price, total_amount,
                 party_name, transaction_date, notes)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""",
                (product_id, kind, qty, price, total, party or None, txn_date, notes or None))
            flash(f"{kind.title()} entry saved successfully.", "success")
            return redirect(url_for("entry"))
        except (ValueError, InvalidOperation, KeyError):
            flash("Please enter valid product, quantity, price and date.", "danger")
        except Error as exc:
            flash(f"Database error: {exc}", "danger")
    return render_template("entry.html", products=products_list, today=str(date.today()))

@app.route("/transactions")
def transactions():
    rows = fetch_all("""
        SELECT t.*, p.name AS product_name, p.unit
        FROM transactions t JOIN products p ON p.id=t.product_id
        ORDER BY t.transaction_date DESC, t.id DESC
    """)
    return render_template("transactions.html", transactions=rows)

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "application": "shop-inventory"
    }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
