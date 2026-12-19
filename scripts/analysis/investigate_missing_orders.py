import pandas as pd

# Membaca dataset
orders = pd.read_parquet("/opt/olist/data/silver/orders")
order_items = pd.read_parquet("/opt/olist/data/silver/order_items")
fact = pd.read_parquet("/opt/olist/data/gold/fact_order_items")

# Menyamakan tipe data order_id
orders["order_id"] = orders["order_id"].astype(str)
order_items["order_id"] = order_items["order_id"].astype(str)
fact["order_id"] = fact["order_id"].astype(str)

# Mengambil daftar order unik
orders_ids = set(orders["order_id"].dropna())
items_ids = set(order_items["order_id"].dropna())
fact_ids = set(fact["order_id"].dropna())

# Mencari order yang tidak muncul di fact
missing_ids = orders_ids - fact_ids

# Memisahkan order yang punya item dan yang tidak punya item
missing_with_items = missing_ids & items_ids
missing_without_items = missing_ids - items_ids

# Mengambil detail order yang hilang
missing_orders = orders[
    orders["order_id"].isin(missing_ids)
]

print("\n===== PERBANDINGAN JUMLAH ORDER =====")
print(f"Silver orders       : {len(orders_ids):,}")
print(f"Silver order_items  : {len(items_ids):,}")
print(f"Gold fact           : {len(fact_ids):,}")
print(f"Order tidak di fact : {len(missing_ids):,}")

print("\n===== INVESTIGASI ORDER HILANG =====")
print(f"Memiliki item       : {len(missing_with_items):,}")
print(f"Tidak memiliki item : {len(missing_without_items):,}")

print("\n===== STATUS ORDER YANG HILANG =====")
print(
    missing_orders["order_status"]
    .value_counts(dropna=False)
    .to_string()
)

print("\n===== CONTOH ORDER YANG HILANG =====")
print(
    missing_orders[
        ["order_id", "order_status"]
    ].head(20).to_string(index=False)
)

# Validasi relasi order_items terhadap orders
orphan_items = items_ids - orders_ids

print("\n===== VALIDASI RELASI ORDER =====")
print(f"Order items tanpa pasangan order : {len(orphan_items):,}")

print("\n===== STATUS VALIDASI =====")
if len(orphan_items) == 0:
    print("PASS: Semua order_items memiliki pasangan di orders.")
else:
    print("WARNING: Ditemukan order_items tanpa pasangan di orders.")
    print("Contoh order_id:")
    print(list(orphan_items)[:20])