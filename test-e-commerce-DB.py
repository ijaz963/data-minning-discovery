#!/usr/bin/env python
# coding: utf-8

# In[1]:


import sqlite3
import os
from datetime import datetime

DB_PATH = "ecommerce.db"
def connect():
    assert os.path.exists(DB_PATH), "Database file not found. Run the generator first."
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def test_table_exists_and_columns():
    conn = connect()
    cur = conn.cursor()
    tables = {row[0] for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    expected = {"customers","products","warehouses","inventory","orders","order_items","shipments"}
    assert expected.issubset(tables)
    # Spot-check columns
    cols_orders = [r[1] for r in cur.execute("PRAGMA table_info(orders)")]
    for col in ["order_id","customer_id","order_date","order_status","payment_method","subtotal","tax","shipping_fee","discount","total","customer_satisfaction"]:
        assert col in cols_orders
def test_row_counts():
    conn = connect()
    cur = conn.cursor()
    orders_count = cur.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    assert orders_count >= 1000

    customers_count = cur.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    products_count = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    assert customers_count >= 500
    assert products_count >= 200
def test_foreign_keys_integrity():
    conn = connect()
    cur = conn.cursor()

    # orders.customer_id references customers
    missing_customers = cur.execute("""
        SELECT COUNT(*) FROM orders o
        LEFT JOIN customers c ON o.customer_id = c.customer_id
        WHERE c.customer_id IS NULL
    """).fetchone()[0]
    assert missing_customers == 0

    # order_items references orders, products, warehouses
    missing_joins = cur.execute("""
        SELECT COUNT(*)
        FROM order_items oi
        LEFT JOIN orders o ON oi.order_id = o.order_id
        LEFT JOIN products p ON oi.product_id = p.product_id
        LEFT JOIN warehouses w ON oi.warehouse_id = w.warehouse_id
        WHERE o.order_id IS NULL OR p.product_id IS NULL OR w.warehouse_id IS NULL
    """).fetchone()[0]
    assert missing_joins == 0

    # shipments references orders (unique)
    unique_orders_in_shipments = cur.execute("""
        SELECT COUNT(*) FROM (
            SELECT order_id, COUNT(*) AS c
            FROM shipments
            GROUP BY order_id
            HAVING c > 1
        )
    """).fetchone()[0]
    assert unique_orders_in_shipments == 0

def test_compound_key_behavior():
    conn = connect()
    cur = conn.cursor()

    # Ensure (order_id, line_number) uniqueness holds
    dupes = cur.execute("""
        SELECT COUNT(*) FROM (
            SELECT order_id, line_number, COUNT(*) AS c
            FROM order_items
            GROUP BY order_id, line_number
            HAVING c > 1
        )
    """).fetchone()[0]
    assert dupes == 0
def test_domain_and_type_expectations():
    conn = connect()
    cur = conn.cursor()

    # Nominal fields: limited categories present
    statuses = set(r[0] for r in cur.execute("SELECT DISTINCT order_status FROM orders"))
    assert statuses.issubset({"Pending","Paid","Shipped","Delivered","Cancelled"})

    payment_methods = set(r[0] for r in cur.execute("SELECT DISTINCT payment_method FROM orders"))
    assert payment_methods.issubset({"Card","PayPal","BankTransfer","Cash"})

    # Ordinal: loyalty tiers limited set
    tiers = set(r[0] for r in cur.execute("SELECT DISTINCT loyalty_tier FROM customers"))
    assert tiers.issubset({"Bronze","Silver","Gold","Platinum"})

    # Interval: timestamps parseable (arbitrary zero, but differences meaningful)
    sample_dates = [r[0] for r in cur.execute("SELECT order_date FROM orders LIMIT 5")]
    for d in sample_dates:
        datetime.fromisoformat(d)  # should not raise

    # Ratio: non-negative quantities and totals
    negatives = cur.execute("""
        SELECT COUNT(*) FROM orders
        WHERE subtotal < 0 OR tax < 0 OR shipping_fee < 0 OR discount < 0 OR total < 0
    """).fetchone()[0]
    assert negatives == 0
def test_consistency_totals_and_items():
    conn = connect()
    cur = conn.cursor()

    # Cross-check: sum of line_totals per order equals subtotal (within rounding tolerance)
    # We'll check 50 random orders
    order_ids = [r[0] for r in cur.execute("SELECT order_id FROM orders ORDER BY RANDOM() LIMIT 50")]
    for oid in order_ids:
        subtotal = cur.execute("SELECT subtotal FROM orders WHERE order_id = ?", (oid,)).fetchone()[0]
        sum_lines = cur.execute("SELECT COALESCE(SUM(line_total),0) FROM order_items WHERE order_id = ?", (oid,)).fetchone()[0]
        assert abs(subtotal - sum_lines) < 0.01

def test_satisfaction_only_for_delivered():
    conn = connect()
    cur = conn.cursor()
    # Satisfaction should be NULL unless Delivered
    non_delivered_with_rating = cur.execute("""
        SELECT COUNT(*) FROM orders
        WHERE order_status <> 'Delivered' AND customer_satisfaction IS NOT NULL
    """).fetchone()[0]
    assert non_delivered_with_rating == 0


# In[ ]:




