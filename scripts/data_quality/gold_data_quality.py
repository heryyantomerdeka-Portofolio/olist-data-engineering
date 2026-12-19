
from pathlib import Path
import pandas as pd


GOLD_PATH = Path("/opt/olist/data/gold")

GOLD_TABLES = [
    "gold_customers",
    "gold_customer_segmentation",
    "gold_products",
    "gold_sales",
    "gold_sellers",
    "dim_customers",
    "dim_products",
    "dim_sellers",
    "dim_date",
    "fact_order_items",
]

PRIMARY_KEYS = {
    "dim_customers": ["customer_id"],
    "dim_products": ["product_id"],
    "dim_sellers": ["seller_id"],
    "dim_date": ["date_key"],
    "fact_order_items": ["order_id", "order_item_id"],
}


def validate_gold_table(table_name):
    file_path = GOLD_PATH / table_name

    if not file_path.exists():
        raise FileNotFoundError(
            f"Gold output tidak ditemukan: {file_path}"
        )

    df = pd.read_parquet(file_path)

    if df.empty:
        raise ValueError(
            f"Tabel {table_name} kosong."
        )

    if len(df.columns) == 0:
        raise ValueError(
            f"Tabel {table_name} tidak memiliki kolom."
        )

    print(
        f"PASS | {table_name} | "
        f"{len(df):,} rows | "
        f"{len(df.columns)} columns"
    )

    return df


def validate_primary_key(table_name, df, key_columns):
    missing_columns = [
        column for column in key_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"{table_name}: kolom primary key tidak ditemukan: "
            f"{missing_columns}"
        )

    if df[key_columns].isnull().any().any():
        raise ValueError(
            f"{table_name}: primary key memiliki NULL."
        )

    duplicate_count = df.duplicated(
        subset=key_columns
    ).sum()

    if duplicate_count > 0:
        raise ValueError(
            f"{table_name}: ditemukan "
            f"{duplicate_count:,} duplicate primary key."
        )

    print(f"PASS | Primary key | {table_name}")


def validate_foreign_key(
    fact_df,
    dimension_df,
    fact_key,
    dimension_key=None,
):
    if dimension_key is None:
        dimension_key = fact_key

    fact_keys = set(
        fact_df[fact_key].dropna().astype(str)
    )

    dimension_keys = set(
        dimension_df[dimension_key].dropna().astype(str)
    )

    unmatched = fact_keys - dimension_keys

    if unmatched:
        raise ValueError(
            f"Foreign key {fact_key}: "
            f"{len(unmatched):,} nilai tidak ditemukan di dimensi."
        )

    print(f"PASS | Foreign key | {fact_key}")


def validate_fact_order_items(df):
    required_columns = [
        "price",
        "freight_value",
        "delivery_days",
        "delivery_delay_days",
        "is_delivered",
        "is_late_delivery",
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(
                f"fact_order_items: kolom {column} tidak ditemukan."
            )

    if (df["price"].dropna() < 0).any():
        raise ValueError("Ditemukan price negatif.")

    if (df["freight_value"].dropna() < 0).any():
        raise ValueError("Ditemukan freight_value negatif.")

    late_delivery = (
        df["is_delivered"].fillna(False).astype(bool)
        & (df["delivery_delay_days"] > 0)
    ).fillna(False)

    actual_late_flag = (
        df["is_late_delivery"].fillna(False).astype(bool)
    )

    if not late_delivery.equals(actual_late_flag):
        raise ValueError(
            "Indikator is_late_delivery tidak konsisten."
        )

    print("PASS | Fact monetary values")
    print("PASS | Delivery delay validation")


def main():
    print("=" * 60)
    print("GOLD DATA QUALITY VALIDATION")
    print("=" * 60)

    gold_data = {}
    total_rows = 0

    # Validasi seluruh 10 tabel Gold
    for table_name in GOLD_TABLES:
        df = validate_gold_table(table_name)
        gold_data[table_name] = df
        total_rows += len(df)

    print("-" * 60)
    print("PRIMARY KEY VALIDATION")

    for table_name, key_columns in PRIMARY_KEYS.items():
        validate_primary_key(
            table_name,
            gold_data[table_name],
            key_columns,
        )

    print("-" * 60)
    print("FOREIGN KEY VALIDATION")

    fact_df = gold_data["fact_order_items"]

    validate_foreign_key(
        fact_df,
        gold_data["dim_customers"],
        "customer_id",
    )

    validate_foreign_key(
        fact_df,
        gold_data["dim_products"],
        "product_id",
    )

    validate_foreign_key(
        fact_df,
        gold_data["dim_sellers"],
        "seller_id",
    )

    validate_foreign_key(
        fact_df,
        gold_data["dim_date"],
        "purchase_date_key",
        "date_key",
    )

    print("-" * 60)
    print("FACT TABLE VALIDATION")

    validate_fact_order_items(fact_df)

    print("-" * 60)
    print(f"Total Gold Rows: {total_rows:,}")
    print("Overall Status: PASS")
    print("=" * 60)


if __name__ == "__main__":
    main()
