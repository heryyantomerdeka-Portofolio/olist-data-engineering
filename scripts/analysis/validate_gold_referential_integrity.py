import pandas as pd

# Membaca seluruh tabel Gold
fact = pd.read_parquet("/opt/olist/data/gold/fact_order_items")

dim_customers = pd.read_parquet(
    "/opt/olist/data/gold/dim_customers"
)

dim_products = pd.read_parquet(
    "/opt/olist/data/gold/dim_products"
)

dim_sellers = pd.read_parquet(
    "/opt/olist/data/gold/dim_sellers"
)

dim_date = pd.read_parquet(
    "/opt/olist/data/gold/dim_date"
)

# Definisi primary key dan foreign key
primary_keys = {
    "dim_customers": (dim_customers, ["customer_id"]),
    "dim_products": (dim_products, ["product_id"]),
    "dim_sellers": (dim_sellers, ["seller_id"]),
    "dim_date": (dim_date, ["date_key"]),
    "fact_order_items": (fact, ["order_id", "order_item_id"]),
}

foreign_keys = {
    "customer_id": (fact, dim_customers, "customer_id"),
    "product_id": (fact, dim_products, "product_id"),
    "seller_id": (fact, dim_sellers, "seller_id"),
    "purchase_date_key": (fact, dim_date, "date_key"),
}

print("\n===== PRIMARY KEY VALIDATION =====")

pk_pass = True

for table_name, (df, columns) in primary_keys.items():
    null_count = df[columns].isna().any(axis=1).sum()
    duplicate_count = df.duplicated(subset=columns).sum()

    status = "PASS" if null_count == 0 and duplicate_count == 0 else "FAIL"

    if status == "FAIL":
        pk_pass = False

    print(
        f"{status} | {table_name} | "
        f"NULL: {null_count:,} | "
        f"Duplicate: {duplicate_count:,}"
    )

print("\n===== FOREIGN KEY VALIDATION =====")

fk_pass = True

for fk_name, (fact_df, dim_df, dim_key) in foreign_keys.items():
    null_count = fact_df[fk_name].isna().sum()

    orphan_count = (
        fact_df.loc[fact_df[fk_name].notna(), fk_name]
        .isin(dim_df[dim_key].dropna())
        .eq(False)
        .sum()
    )

    status = "PASS" if null_count == 0 and orphan_count == 0 else "FAIL"

    if status == "FAIL":
        fk_pass = False

    print(
        f"{status} | {fk_name} | "
        f"NULL: {null_count:,} | "
        f"Orphan: {orphan_count:,}"
    )

print("\n===== OVERALL RESULT =====")

if pk_pass and fk_pass:
    print("PASS: Gold primary key and foreign key validation.")
else:
    print("FAIL: Gold integrity issues detected.")