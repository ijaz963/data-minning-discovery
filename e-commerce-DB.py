#!/usr/bin/env python
# coding: utf-8

# In[7]:


import sqlite3
import random
import string
from datetime import datetime, timedelta


# In[9]:


DB_PATH = "ecommerce.db"
random.seed(42)

def rand_choice_weighted(choices, weights):
    return random.choices(choices, weights=weights, k=1)[0]

def rand_email(first, last, domain_pool):
    domain = random.choice(domain_pool)
    handle = f"{first.lower()}.{last.lower()}{random.randint(1,9999)}"
    return f"{handle}@{domain}"

def rand_phone():
    return f"+{random.randint(1,99)}-{random.randint(100,999)}-{random.randint(100,999)}-{random.randint(1000,9999)}"

def rand_name():
    first_pool = ["Ava","Noah","Olivia","Liam","Emma","Mia","Ethan","Sophia","James","Amelia","Isabella","Lucas","Mason","Charlotte","Henry","Leo","Emily","Jack","Chloe","Isaac","Zara","Aiden","Layla","Jacob","Grace"]
    last_pool = ["Smith","Johnson","Brown","Williams","Jones","Garcia","Miller","Davis","Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson","Thomas","Taylor","Moore","Jackson","Martin","Lee","Perez","Thompson","White","Harris"]
    return random.choice(first_pool), random.choice(last_pool)
def rand_sku():
    return "".join(random.choices(string.ascii_uppercase, k=3)) + "-" + "".join(random.choices(string.digits, k=6))

def rand_city_country():
    cities = [
        ("London","UK"),("Manchester","UK"),("Birmingham","UK"),
        ("Dublin","Ireland"),("Cork","Ireland"),
        ("Berlin","Germany"),("Munich","Germany"),
        ("Paris","France"),("Lyon","France"),
        ("Madrid","Spain"),("Barcelona","Spain"),
        ("Warsaw","Poland"),("Prague","Czechia"),
        ("Lisbon","Portugal"),("Rome","Italy"),("Milan","Italy"),
        ("Amsterdam","Netherlands"),("Brussels","Belgium")
    ]
    return random.choice(cities)

def rand_category():
    return random.choice([
        "Electronics","Home","Kitchen","Books","Toys","Sports","Beauty","Garden","Automotive","Pets","Office"
    ])
def rand_carrier():
    return random.choice(["DHL","UPS","FedEx","Royal Mail","DPD","GLS"])

def make_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


# In[11]:


def create_schema(conn):
    ddl = """
    PRAGMA foreign_keys = ON;
    CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT,
        country TEXT NOT NULL,
        loyalty_tier TEXT NOT NULL CHECK (loyalty_tier IN ('Bronze','Silver','Gold','Platinum')),
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS products (
        product_id INTEGER PRIMARY KEY,
        sku TEXT UNIQUE NOT NULL,
        product_name TEXT NOT NULL,
        category TEXT NOT NULL,
        unit_price REAL NOT NULL CHECK (unit_price >= 0),
        unit_cost REAL NOT NULL CHECK (unit_cost >= 0),
        is_active INTEGER NOT NULL CHECK (is_active IN (0,1))
    );
    CREATE TABLE IF NOT EXISTS warehouses (
        warehouse_id INTEGER PRIMARY KEY,
        code TEXT UNIQUE NOT NULL,
        city TEXT NOT NULL,
        country TEXT NOT NULL,
        ambient_temperature_c REAL NOT NULL,
        capacity_units INTEGER NOT NULL CHECK (capacity_units >= 0)
    );
    CREATE TABLE IF NOT EXISTS inventory (
        warehouse_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity_on_hand INTEGER NOT NULL CHECK (quantity_on_hand >= 0),
        reorder_point INTEGER NOT NULL CHECK (reorder_point >= 0),
        PRIMARY KEY (warehouse_id, product_id),
        FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE
    );
    CREATE TABLE IF NOT EXISTS orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        order_date TEXT NOT NULL,
        order_status TEXT NOT NULL CHECK (order_status IN ('Pending','Paid','Shipped','Delivered','Cancelled')),
        payment_method TEXT NOT NULL CHECK (payment_method IN ('Card','PayPal','BankTransfer','Cash')),
        subtotal REAL NOT NULL CHECK (subtotal >= 0),
        tax REAL NOT NULL CHECK (tax >= 0),
        shipping_fee REAL NOT NULL CHECK (shipping_fee >= 0),
        discount REAL NOT NULL CHECK (discount >= 0),
        total REAL NOT NULL CHECK (total >= 0),
        customer_satisfaction INTEGER CHECK (customer_satisfaction BETWEEN 1 AND 5),
        FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE RESTRICT
    );
    CREATE TABLE IF NOT EXISTS order_items (
        order_id INTEGER NOT NULL,
        line_number INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        warehouse_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        unit_price REAL NOT NULL CHECK (unit_price >= 0),
        line_total REAL NOT NULL CHECK (line_total >= 0),
        PRIMARY KEY (order_id, line_number),
        FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
        FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT,
        FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id) ON DELETE RESTRICT
    );
    CREATE TABLE IF NOT EXISTS shipments (
        shipment_id INTEGER PRIMARY KEY,
        order_id INTEGER NOT NULL UNIQUE,
        warehouse_id INTEGER NOT NULL,
        carrier TEXT NOT NULL,
        service_level TEXT NOT NULL CHECK (service_level IN ('Economy','Standard','Express','Overnight')),
        shipped_date TEXT,
        delivered_date TEXT,
        shipping_cost REAL NOT NULL CHECK (shipping_cost >= 0),
        FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
        FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id) ON DELETE RESTRICT
    );
    """
    conn.executescript(ddl)
def generate_customers(conn, n=600):
    domains = ["mail.com","example.com","gmail.com","outlook.com","yahoo.com","proton.me"]
    tiers = ["Bronze","Silver","Gold","Platinum"]
    tier_weights = [0.5, 0.3, 0.15, 0.05]
    countries = ["UK","Ireland","Germany","France","Spain","Italy","Netherlands","Belgium","Poland","Portugal","Czechia"]
    base_date = datetime.now() - timedelta(days=365*2)

    rows = []
    for _ in range(n):
        first, last = rand_name()
        email = rand_email(first, last, domains)
        phone = rand_phone()
        country = rand_choice_weighted(countries, [0.25,0.05,0.1,0.1,0.1,0.1,0.08,0.05,0.04,0.02,0.01])
        tier = rand_choice_weighted(tiers, tier_weights)
        created_at = (base_date + timedelta(days=random.randint(0, 365*2),
                                            seconds=random.randint(0, 86400))).isoformat()
        rows.append((first, last, email, phone, country, tier, created_at))

    conn.executemany("""
        INSERT INTO customers (first_name,last_name,email,phone,country,loyalty_tier,created_at)
        VALUES (?,?,?,?,?,?,?)
    """, rows)
def generate_products(conn, n=250):
    rows = []
    for i in range(n):
        sku = rand_sku()
        name = f"Product {i+1}"
        category = rand_category()
        # unit_cost ~ lognormal, unit_price ~ markup 1.3–2.1x
        unit_cost = round(max(1.0, random.lognormvariate(1.2, 0.6)), 2)
        unit_price = round(unit_cost * random.uniform(1.3, 2.1), 2)
        is_active = rand_choice_weighted([1,0], [0.85,0.15])
        rows.append((sku, name, category, unit_price, unit_cost, is_active))

    conn.executemany("""
        INSERT INTO products (sku,product_name,category,unit_price,unit_cost,is_active)
        VALUES (?,?,?,?,?,?)
    """, rows)
def generate_warehouses(conn, n=8):
    rows = []
    used_codes = set()
    for _ in range(n):
        city, country = rand_city_country()
        # code: 2 letters + 2 digits
        while True:
            code = "".join(random.choices(string.ascii_uppercase, k=2)) + "".join(random.choices(string.digits, k=2))
            if code not in used_codes:
                used_codes.add(code)
                break
        ambient_temp = round(random.uniform(8.0, 24.0), 1)  # interval
        capacity_units = random.randint(20000, 200000)      # ratio
        rows.append((code, city, country, ambient_temp, capacity_units))

    conn.executemany("""
        INSERT INTO warehouses (code,city,country,ambient_temperature_c,capacity_units)
        VALUES (?,?,?,?,?)
    """, rows)
def generate_inventory(conn):
    # Inventory for all active products distributed across warehouses
    wh_ids = [row[0] for row in conn.execute("SELECT warehouse_id FROM warehouses").fetchall()]
    prod_rows = conn.execute("SELECT product_id, is_active FROM products").fetchall()
    rows = []
    for pid, is_active in prod_rows:
        if is_active == 0 and random.random() < 0.7:
            # inactive products are often not stocked
            continue
        # stocked in 1–3 warehouses
        num_wh = rand_choice_weighted([1,2,3],[0.6,0.3,0.1])
        wh_sample = random.sample(wh_ids, k=num_wh)
        for wid in wh_sample:
            qoh = random.randint(0, 800)                 # ratio
            reorder = random.randint(20, 200)            # ratio
            rows.append((wid, pid, qoh, reorder))

    conn.executemany("""
        INSERT INTO inventory (warehouse_id,product_id,quantity_on_hand,reorder_point)
        VALUES (?,?,?,?)
    """, rows)
def generate_orders_and_items(conn, n_orders=1200):
    cust_ids = [row[0] for row in conn.execute("SELECT customer_id FROM customers").fetchall()]
    prods = conn.execute("SELECT product_id, unit_price, is_active FROM products").fetchall()
    active_prods = [(pid, price) for pid, price, active in prods if active == 1]
    all_wh = [row[0] for row in conn.execute("SELECT warehouse_id FROM warehouses").fetchall()]
    order_statuses = ["Pending","Paid","Shipped","Delivered","Cancelled"]
    status_weights = [0.05, 0.25, 0.25, 0.40, 0.05]
    pay_methods = ["Card","PayPal","BankTransfer","Cash"]
    pay_weights = [0.65,0.25,0.08,0.02]

    start_date = datetime.now() - timedelta(days=365)
    orders_rows = []
    items_rows = []
    shipments_rows = []

    for oid in range(1, n_orders+1):
        customer_id = random.choice(cust_ids)
        order_date = (start_date + timedelta(days=random.randint(0, 365),
                                             seconds=random.randint(0, 86400))).isoformat()
        status = rand_choice_weighted(order_statuses, status_weights)
        payment_method = rand_choice_weighted(pay_methods, pay_weights)
        # basket size: 1–5 items, skewed to small
        basket_size = rand_choice_weighted([1,2,3,4,5],[0.55,0.25,0.12,0.05,0.03])

        subtotal = 0.0
        tax_rate = rand_choice_weighted([0.0,0.05,0.1,0.2],[0.02,0.08,0.25,0.65])  # EU-like
        shipping_fee = round(rand_choice_weighted([0, 3.99, 5.99, 9.99, 14.99],[0.15,0.25,0.35,0.2,0.05]),2)
        discount = 0.0

        # pick items
        line_no = 1
        for _ in range(basket_size):
            pid, unit_price = random.choice(active_prods)
            quantity = rand_choice_weighted([1,2,3,4],[0.75,0.18,0.05,0.02])
            line_total = round(unit_price * quantity, 2)
            subtotal += line_total
            warehouse_id = random.choice(all_wh)
            items_rows.append((oid, line_no, pid, warehouse_id, quantity, unit_price, line_total))
            line_no += 1

        # loyalty discounts
        # (look up customer tier)
        tier = conn.execute("SELECT loyalty_tier FROM customers WHERE customer_id = ?", (customer_id,)).fetchone()[0]
        tier_discount_map = {"Bronze": 0.00, "Silver": 0.02, "Gold": 0.05, "Platinum": 0.08}
        discount = round(subtotal * tier_discount_map[tier], 2)
        tax = round((subtotal - discount) * tax_rate, 2)
        total = round(subtotal - discount + tax + shipping_fee, 2)

        # customer satisfaction only for Delivered, skewed positively
        satisfaction = None
        if status == "Delivered":
            satisfaction = rand_choice_weighted([3,4,5,2,1],[0.2,0.35,0.35,0.07,0.03])

        orders_rows.append((customer_id, order_date, status, payment_method,
                            round(subtotal,2), tax, shipping_fee, discount, total, satisfaction))

        # shipments for Shipped/Delivered
        if status in ("Shipped","Delivered"):
            warehouse_id = random.choice(all_wh)
            carrier = rand_carrier()
            service_level = rand_choice_weighted(["Economy","Standard","Express","Overnight"], [0.1,0.6,0.25,0.05])
            shipped_date = datetime.fromisoformat(order_date) + timedelta(days=random.randint(0,3))
            delivered_date = None
            if status == "Delivered":
                delivered_date = shipped_date + timedelta(days=rand_choice_weighted([1,2,3,4],[0.4,0.4,0.15,0.05]))
            shipping_cost = round(rand_choice_weighted([3.0,6.0,10.0,18.0,30.0],[0.15,0.35,0.35,0.12,0.03]),2)
            shipments_rows.append((oid, warehouse_id, carrier, service_level,
                                   shipped_date.isoformat(),
                                   delivered_date.isoformat() if delivered_date else None,
                                   shipping_cost))

    # Insert orders
    conn.executemany("""
        INSERT INTO orders (customer_id,order_date,order_status,payment_method,subtotal,tax,shipping_fee,discount,total,customer_satisfaction)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """, orders_rows)

    # Insert items
    conn.executemany("""
        INSERT INTO order_items (order_id,line_number,product_id,warehouse_id,quantity,unit_price,line_total)
        VALUES (?,?,?,?,?,?,?)
    """, items_rows)

    # Insert shipments
    conn.executemany("""
        INSERT INTO shipments (order_id,warehouse_id,carrier,service_level,shipped_date,delivered_date,shipping_cost)
        VALUES (?,?,?,?,?,?,?)
    """, shipments_rows)


# In[13]:


def main():
    conn = make_connection()
    with conn:
        create_schema(conn)
        generate_customers(conn, n=600)
        generate_products(conn, n=250)
        generate_warehouses(conn, n=8)
        generate_inventory(conn)
        generate_orders_and_items(conn, n_orders=1200)
    conn.close()
    print(f"Database generated at {DB_PATH}")

if __name__ == "__main__":
    main()

