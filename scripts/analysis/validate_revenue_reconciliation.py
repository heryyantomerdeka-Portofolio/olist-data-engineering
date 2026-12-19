import pandas as pd

# Membaca data Silver dan Gold
silver_items = pd.read_parquet(
    "/opt/olist/data/silver/order_items"
)

gold_fact = pd.read_parquet(
    "/opt/olist/data/gold/fact_order_items"
)

# Menghitung total transaksi Silver
silver_price = silver_items["price"].sum()
silver_freight = silver_items["freight_value"].sum()

# Menghitung total transaksi Gold
gold_price = gold_fact["price"].sum()
gold_freight = gold_fact["freight_value"].sum()

# Membandingkan hasil
price_diff = silver_price - gold_price
freight_diff = silver_freight - gold_freight

print("\n===== REVENUE RECONCILIATION =====")

print(f"Silver total price   : R$ {silver_price:,.2f}")
print(f"Gold total price     : R$ {gold_price:,.2f}")
print(f"Price difference     : R$ {price_diff:,.2f}")

print()

print(f"Silver freight       : R$ {silver_freight:,.2f}")
print(f"Gold freight         : R$ {gold_freight:,.2f}")
print(f"Freight difference   : R$ {freight_diff:,.2f}")

print("\n===== VALIDATION STATUS =====")

if abs(price_diff) <= 0.01 and abs(freight_diff) <= 0.01:
    print("PASS: Revenue Silver dan Gold konsisten.")
else:
    print("FAIL: Ditemukan perbedaan nilai transaksi.")