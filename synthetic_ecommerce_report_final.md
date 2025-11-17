# Synthetic E‑Commerce Database Generation Using SQLite

## 1. Introduction
This report documents the creation of a synthetic e-commerce database using SQLite. The dataset is designed for analytics, SQL practice, and educational purposes. It mimics real-world e-commerce behavior while ensuring privacy and reproducibility.

## 2. Data Generation Approach
- **Randomization:**
  - Names, emails, and phone numbers generated from pools of common names and randomized handles.
  - Weighted random choices for realistic distributions (e.g., loyalty tiers: Bronze 50%, Silver 30%, Gold 15%, Platinum 5%).
- **Pricing:**
  - Product costs follow a lognormal distribution to reflect skewed real-world pricing.
- **Temporal Realism:**
  - Customer creation dates spread across the last two years.
  - Orders distributed across the last year with logical shipment and delivery dates.
- **Reproducibility:**
  - Fixed random seed (`random.seed(42)`) ensures consistent results.

## 3. Database Schema
The database contains **seven tables** with foreign keys and compound keys to enforce integrity:

- **customers**: `customer_id (PK), first_name, last_name, email (UNIQUE), phone, country, loyalty_tier, created_at`
- **products**: `product_id (PK), sku (UNIQUE), product_name, category, unit_price, unit_cost, is_active`
- **warehouses**: `warehouse_id (PK), code (UNIQUE), city, country, ambient_temperature_c, capacity_units`
- **inventory**: Composite PK `(warehouse_id, product_id)`, quantity_on_hand, reorder_point
- **orders**: `order_id (PK), customer_id (FK), order_date, order_status, payment_method, subtotal, tax, shipping_fee, discount, total, customer_satisfaction`
- **order_items**: Composite PK `(order_id, line_number)`, quantity, unit_price, line_total
- **shipments**: `shipment_id (PK), order_id (FK, UNIQUE), warehouse_id (FK), carrier, service_level, shipped_date, delivered_date, shipping_cost`

**Data Types:**
- Nominal: country, category, carrier, payment_method, order_status, loyalty_tier
- Ordinal: loyalty_tier, customer_satisfaction
- Interval: timestamps, ambient_temperature_c
- Ratio: prices, costs, quantities, totals

## 4. Key Features
- **Normalization:** Separate tables for customers, products, warehouses.
- **Constraints:**  
  - CHECK for valid categories and non-negative values  
  - UNIQUE for emails and SKUs  
  - Foreign keys for referential integrity  
- **Supported Queries:**  
  - Average order value by loyalty tier  
  - Inventory shortages across warehouses  
  - Shipment delays by carrier  

## 5. Ethical and Privacy Considerations
- All data is synthetic and randomly generated.
- No real personal data used.
- Weighted distributions are illustrative, not representative.
- Safe for teaching and analytics.

## 6. Reproducibility and Usage
- Run `python generate_ecommerce.py` to create `ecommerce.db`.
- Database includes:
  - ~600 customers
  - 250 products
  - 8 warehouses
  - 1200 orders
  - Thousands of order items
- Example queries:
  - **Average Order Value by Loyalty Tier**
  - **Shipment Delay Analysis**
  - **Inventory Shortage Report**

