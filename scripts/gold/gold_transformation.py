
from pathlib import Path
import pandas as pd
import os
import tempfile

# MENENTUKAN LOKASI DATA

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_ROOT = (
    Path("/opt/olist/data")
    if Path("/opt/olist/data").exists()
    else PROJECT_ROOT / "data"
)

SILVER_PATH = DATA_ROOT / "silver"
GOLD_PATH = DATA_ROOT / "gold"

GOLD_PATH.mkdir(parents=True, exist_ok=True)


# MEMBACA DATA SILVER

def load_silver_data():

    required_tables = [
        "orders",
        "order_items",
        "order_payments",
        "customers",
        "products",
        "sellers",
        "category_translation"
    ]

    silver_data = {}

    for table_name in required_tables:

        file_path = SILVER_PATH / table_name

        silver_data[table_name] = pd.read_parquet(
            file_path,
            engine="pyarrow"
        )

        print(
            f"{table_name}: "
            f"{len(silver_data[table_name]):,} baris berhasil dimuat"
        )

    return silver_data


# GOLD SALES PERFORMANCE

def create_gold_sales(silver_data):

    orders_df = silver_data["orders"]
    items_df = silver_data["order_items"]

    sales_data = orders_df[
        ["order_id", "order_purchase_timestamp"]
    ].merge(
        items_df[
            ["order_id", "order_item_id", "price", "freight_value"]
        ],
        on="order_id",
        how="inner"
    )

    sales_data["sales_month"] = (
        pd.to_datetime(sales_data["order_purchase_timestamp"])
        .dt.to_period("M")
        .astype(str)
    )

    gold_sales = (
        sales_data
        .groupby("sales_month", as_index=False)
        .agg(
            total_orders=("order_id", "nunique"),
            total_items=("order_item_id", "count"),
            total_sales=("price", "sum"),
            total_freight=("freight_value", "sum")
        )
    )

    gold_sales[["total_sales", "total_freight"]] = (
        gold_sales[["total_sales", "total_freight"]].round(2)
    )

    return gold_sales


# GOLD PRODUCT PERFORMANCE

def create_gold_products(silver_data):

    items_df = silver_data["order_items"]
    products_df = silver_data["products"]

    gold_products = (
        items_df
        .groupby("product_id", as_index=False)
        .agg(
            total_orders=("order_id", "nunique"),
            units_sold=("order_item_id", "count"),
            total_sales=("price", "sum")
        )
        .merge(
            products_df[
                ["product_id", "product_category_name"]
            ],
            on="product_id",
            how="left",
            validate="many_to_one"
        )
    )

    gold_products["total_sales"] = gold_products["total_sales"].round(2)

    return gold_products.sort_values(
        "total_sales",
        ascending=False
    ).reset_index(drop=True)


# GOLD SELLER PERFORMANCE

def create_gold_sellers(silver_data):

    items_df = silver_data["order_items"]
    sellers_df = silver_data["sellers"]

    gold_sellers = (
        items_df
        .groupby("seller_id", as_index=False)
        .agg(
            total_orders=("order_id", "nunique"),
            units_sold=("order_item_id", "count"),
            total_sales=("price", "sum"),
            total_freight=("freight_value", "sum")
        )
        .merge(
            sellers_df[
                ["seller_id", "seller_city", "seller_state"]
            ],
            on="seller_id",
            how="left",
            validate="many_to_one"
        )
    )

    gold_sellers[["total_sales", "total_freight"]] = (
        gold_sellers[["total_sales", "total_freight"]].round(2)
    )

    return gold_sellers.sort_values(
        "total_sales",
        ascending=False
    ).reset_index(drop=True)


# GOLD CUSTOMER PERFORMANCE

def create_gold_customers(silver_data):

    orders_df = silver_data["orders"]
    payments_df = silver_data["order_payments"]
    customers_df = silver_data["customers"]

    customer_orders = orders_df[
        ["order_id", "customer_id"]
    ].merge(
        payments_df[
            ["order_id", "payment_value"]
        ],
        on="order_id",
        how="left"
    )

    gold_customers = (
        customer_orders
        .groupby("customer_id", as_index=False)
        .agg(
            total_orders=("order_id", "nunique"),
            total_spent=("payment_value", "sum")
        )
        .merge(
            customers_df[
                [
                    "customer_id",
                    "customer_unique_id",
                    "customer_city",
                    "customer_state"
                ]
            ],
            on="customer_id",
            how="left",
            validate="one_to_one"
        )
    )

    gold_customers["total_spent"] = (
        gold_customers["total_spent"].round(2)
    )

    return gold_customers.sort_values(
        "total_spent",
        ascending=False
    ).reset_index(drop=True)


# GOLD CUSTOMER SEGMENTATION

def create_gold_customer_segmentation(silver_data):

    orders_df = silver_data["orders"]
    payments_df = silver_data["order_payments"]
    customers_df = silver_data["customers"]

    customer_orders = (
        orders_df[
            ["order_id", "customer_id"]
        ]
        .merge(
            customers_df[
                ["customer_id", "customer_unique_id"]
            ],
            on="customer_id",
            how="left",
            validate="many_to_one"
        )
        .merge(
            payments_df[
                ["order_id", "payment_value"]
            ],
            on="order_id",
            how="left"
        )
    )

    gold_segmentation = (
        customer_orders
        .groupby("customer_unique_id", as_index=False)
        .agg(
            total_orders=("order_id", "nunique"),
            total_spent=("payment_value", "sum")
        )
    )

    gold_segmentation["total_spent"] = (
        gold_segmentation["total_spent"].round(2)
    )

    gold_segmentation["customer_segment"] = (
        gold_segmentation["total_orders"]
        .apply(
            lambda count: (
                "Repeat Customer"
                if count > 1
                else "One-Time Customer"
            )
        )
    )

    return gold_segmentation


# DIMENSION CUSTOMERS

def create_dim_customers(silver_data):

    customers_df = silver_data["customers"]

    dim_customers = customers_df[
        [
            "customer_id",
            "customer_unique_id",
            "customer_zip_code_prefix",
            "customer_city",
            "customer_state"
        ]
    ].drop_duplicates(subset=["customer_id"])

    return dim_customers.reset_index(drop=True)


# DIMENSION PRODUCTS

def create_dim_products(silver_data):

    products_df = silver_data["products"]
    categories_df = silver_data["category_translation"]

    dim_products = products_df.merge(
        categories_df[
            [
                "product_category_name",
                "product_category_name_english"
            ]
        ],
        on="product_category_name",
        how="left",
        validate="many_to_one"
    )

    return dim_products.reset_index(drop=True)


# DIMENSION SELLERS

def create_dim_sellers(silver_data):

    sellers_df = silver_data["sellers"]

    dim_sellers = sellers_df[
        [
            "seller_id",
            "seller_zip_code_prefix",
            "seller_city",
            "seller_state"
        ]
    ].drop_duplicates(subset=["seller_id"])

    return dim_sellers.reset_index(drop=True)


# DIMENSION DATE

def create_dim_date(silver_data):

    orders_df = silver_data["orders"]

    dates = pd.to_datetime(
        orders_df["order_purchase_timestamp"],
        errors="coerce"
    ).dropna().dt.normalize().drop_duplicates()

    dim_date = pd.DataFrame({
        "date": dates
    })

    dim_date["date_key"] = (
        dim_date["date"].dt.strftime("%Y%m%d").astype("int64")
    )

    dim_date["day"] = dim_date["date"].dt.day
    dim_date["month"] = dim_date["date"].dt.month
    dim_date["month_name"] = dim_date["date"].dt.month_name()
    dim_date["quarter"] = dim_date["date"].dt.quarter
    dim_date["year"] = dim_date["date"].dt.year
    dim_date["day_of_week"] = dim_date["date"].dt.dayofweek + 1
    dim_date["day_name"] = dim_date["date"].dt.day_name()
    dim_date["is_weekend"] = dim_date["day_of_week"].isin([6, 7])

    return dim_date.sort_values("date").reset_index(drop=True)


# FACT ORDER ITEMS

def create_fact_order_items(silver_data):

    items_df = silver_data["order_items"].copy()
    orders_df = silver_data["orders"].copy()
    customers_df = silver_data["customers"].copy()
    products_df = silver_data["products"].copy()
    sellers_df = silver_data["sellers"].copy()

    fact = items_df.merge(
        orders_df[
            [
                "order_id",
                "customer_id",
                "order_status",
                "order_purchase_timestamp",
                "order_delivered_customer_date",
                "order_estimated_delivery_date"
            ]
        ],
        on="order_id",
        how="inner",
        validate="many_to_one"
    )

    fact = fact.merge(
        customers_df[["customer_id"]],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    fact = fact.merge(
        products_df[["product_id"]],
        on="product_id",
        how="left",
        validate="many_to_one"
    )

    fact = fact.merge(
        sellers_df[["seller_id"]],
        on="seller_id",
        how="left",
        validate="many_to_one"
    )

    fact["order_purchase_timestamp"] = pd.to_datetime(
        fact["order_purchase_timestamp"],
        errors="coerce"
    )

    fact["order_delivered_customer_date"] = pd.to_datetime(
        fact["order_delivered_customer_date"],
        errors="coerce"
    )

    fact["order_estimated_delivery_date"] = pd.to_datetime(
        fact["order_estimated_delivery_date"],
        errors="coerce"
    )

    fact["delivery_days"] = (
        fact["order_delivered_customer_date"]
        - fact["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400

    fact["delivery_delay_days"] = (
        fact["order_delivered_customer_date"]
        - fact["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400

    fact["is_delivered"] = (
        fact["order_delivered_customer_date"].notna()
    )

    fact["is_late_delivery"] = (
        fact["is_delivered"]
        & (fact["delivery_delay_days"] > 0)
    )

    fact["purchase_date_key"] = (
        fact["order_purchase_timestamp"]
        .dt.strftime("%Y%m%d")
    )

    fact["purchase_date_key"] = pd.to_numeric(
        fact["purchase_date_key"],
        errors="coerce"
    ).astype("Int64")

    fact["order_item_id"] = pd.to_numeric(
        fact["order_item_id"],
        errors="coerce"
    ).astype("Int64")

    fact["price"] = fact["price"].round(2)
    fact["freight_value"] = fact["freight_value"].round(2)

    fact = fact[
        [
            "order_id",
            "order_item_id",
            "customer_id",
            "product_id",
            "seller_id",
            "purchase_date_key",
            "order_status",
            "price",
            "freight_value",
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
            "delivery_days",
            "delivery_delay_days",
            "is_delivered",
            "is_late_delivery"
        ]
    ]

    return fact.reset_index(drop=True)


# VALIDASI DAN SIMPAN GOLD

def save_gold_tables(gold_tables):

    primary_keys = {
        "gold_sales": ["sales_month"],
        "gold_products": ["product_id"],
        "gold_sellers": ["seller_id"],
        "gold_customers": ["customer_id"],
        "gold_customer_segmentation": ["customer_unique_id"],
        "dim_customers": ["customer_id"],
        "dim_products": ["product_id"],
        "dim_sellers": ["seller_id"],
        "dim_date": ["date_key"],
        "fact_order_items": ["order_id", "order_item_id"]
    }

    # Validasi seluruh tabel sebelum menyimpan

    for table_name, dataframe in gold_tables.items():

        if dataframe.empty:
            raise ValueError(
                f"{table_name}: DataFrame kosong."
            )

        keys = primary_keys[table_name]

        if dataframe[keys].isnull().any().any():
            raise ValueError(
                f"{table_name}: Primary key kosong."
            )

        if dataframe.duplicated(subset=keys).any():
            raise ValueError(
                f"{table_name}: Primary key duplikat."
            )

        print(
            f"{table_name}: validasi PASS "
            f"({len(dataframe):,} baris)"
        )

    # Simpan setiap tabel menggunakan file sementara

    for table_name, dataframe in gold_tables.items():

        output_path = GOLD_PATH / table_name
        temp_path = None

        try:

            with tempfile.NamedTemporaryFile(
                dir=GOLD_PATH,
                suffix=".parquet",
                delete=False
            ) as temp_file:
                temp_path = Path(temp_file.name)

            dataframe.to_parquet(
                temp_path,
                engine="pyarrow",
                index=False
            )

            check_df = pd.read_parquet(
                temp_path,
                engine="pyarrow"
            )

            if len(check_df) != len(dataframe):
                raise ValueError(
                    f"{table_name}: Jumlah baris tidak sesuai."
                )

            os.replace(temp_path, output_path)

            print(
                f"{table_name}: berhasil disimpan "
                f"({len(dataframe):,} baris)"
            )

        except Exception:

            if temp_path is not None and temp_path.exists():
                temp_path.unlink()

            raise

    print("\nTotal tabel Gold tersimpan:", len(gold_tables))


# MENJALANKAN PIPELINE

def main():

    print("Memulai Gold Transformation Pipeline...\n")

    silver_data = load_silver_data()

    gold_tables = {
        "gold_sales": create_gold_sales(silver_data),
        "gold_products": create_gold_products(silver_data),
        "gold_sellers": create_gold_sellers(silver_data),
        "gold_customers": create_gold_customers(silver_data),
        "gold_customer_segmentation": create_gold_customer_segmentation(silver_data),
        "dim_customers": create_dim_customers(silver_data),
        "dim_products": create_dim_products(silver_data),
        "dim_sellers": create_dim_sellers(silver_data),
        "dim_date": create_dim_date(silver_data),
        "fact_order_items": create_fact_order_items(silver_data)
    }

    save_gold_tables(gold_tables)

    print("\nGold Transformation Pipeline selesai.")


if __name__ == "__main__":
    main()
