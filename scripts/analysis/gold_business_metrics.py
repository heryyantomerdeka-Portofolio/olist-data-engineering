from pathlib import Path
import pandas as pd

GOLD_PATH = Path("/opt/olist/data/gold")
OUTPUT_PATH = GOLD_PATH / "business_metrics"
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

FACT_FILE = GOLD_PATH / "fact_order_items"
PRODUCT_FILE = GOLD_PATH / "dim_products"
SELLER_FILE = GOLD_PATH / "dim_sellers"

REQUIRED_FACT_COLUMNS = [
    "order_id",
    "product_id",
    "seller_id",
    "order_status",
    "price",
    "freight_value",
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "delivery_days",
    "delivery_delay_days",
    "is_delivered",
    "is_late_delivery",
]


def load_data():
    for path in [FACT_FILE, PRODUCT_FILE, SELLER_FILE]:
        if not path.exists():
            raise FileNotFoundError(f"File Gold tidak ditemukan: {path}")

    fact = pd.read_parquet(FACT_FILE)
    products = pd.read_parquet(PRODUCT_FILE)
    sellers = pd.read_parquet(SELLER_FILE)

    missing = [c for c in REQUIRED_FACT_COLUMNS if c not in fact.columns]
    if missing:
        raise ValueError(f"Kolom fact_order_items tidak ditemukan: {missing}")

    return fact, products, sellers


def main():
    print("=" * 70)
    print("OLIST BUSINESS METRICS")
    print("=" * 70)

    fact, products, sellers = load_data()

    # Pastikan kolom numerik dan tanggal memiliki tipe yang sesuai.
    fact["price"] = pd.to_numeric(fact["price"], errors="coerce")
    fact["freight_value"] = pd.to_numeric(
        fact["freight_value"], errors="coerce"
    )
    fact["order_purchase_timestamp"] = pd.to_datetime(
        fact["order_purchase_timestamp"], errors="coerce"
    )
    fact["delivery_days"] = pd.to_numeric(
        fact["delivery_days"], errors="coerce"
    )
    fact["delivery_delay_days"] = pd.to_numeric(
        fact["delivery_delay_days"], errors="coerce"
    )

    # Metrik penjualan dihitung dari baris item.
    total_item_revenue = fact["price"].sum()
    total_freight = fact["freight_value"].sum()
    total_order_value_including_freight = (
        total_item_revenue + total_freight
    )
    total_orders = fact["order_id"].nunique()
    total_items = len(fact)
    average_order_value = (
        total_item_revenue / total_orders if total_orders else 0
    )
    average_items_per_order = (
        total_items / total_orders if total_orders else 0
    )

    # Buat satu baris per order agar metrik pengiriman tidak menghitung
    # order yang memiliki banyak item berulang kali.
    order_columns = [
        "order_id",
        "order_status",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "delivery_days",
        "delivery_delay_days",
        "is_delivered",
        "is_late_delivery",
    ]

    orders = fact[order_columns].drop_duplicates(subset=["order_id"]).copy()

    delivered_mask = orders["is_delivered"].fillna(False).astype(bool)
    late_mask = orders["is_late_delivery"].fillna(False).astype(bool)

    delivered_orders = orders.loc[delivered_mask]
    late_delivered_orders = orders.loc[delivered_mask & late_mask]

    delivered_count = len(delivered_orders)
    late_order_count = len(late_delivered_orders)

    late_delivery_rate = (
        late_order_count / delivered_count * 100
        if delivered_count else 0
    )

    average_delivery_days = delivered_orders["delivery_days"].mean()
    average_delay_days_for_late_orders = (
        late_delivered_orders["delivery_delay_days"].mean()
    )

    # Ringkasan KPI.
    summary = pd.DataFrame(
        [
            ["Total item revenue (price only)", total_item_revenue],
            ["Total freight value", total_freight],
            [
                "Total item revenue + freight",
                total_order_value_including_freight,
            ],
            ["Unique orders", total_orders],
            ["Order items", total_items],
            ["Average order value (price only)", average_order_value],
            ["Average items per order", average_items_per_order],
            ["Delivered orders", delivered_count],
            ["Late delivered orders", late_order_count],
            ["Late delivery rate (%)", late_delivery_rate],
            ["Average delivery days", average_delivery_days],
            [
                "Average delay days among late orders",
                average_delay_days_for_late_orders,
            ],
        ],
        columns=["metric", "value"],
    )

    # Tren bulanan berdasarkan tanggal pembelian.
    valid_purchase_dates = fact.dropna(
        subset=["order_purchase_timestamp"]
    ).copy()
    valid_purchase_dates["purchase_month"] = (
        valid_purchase_dates["order_purchase_timestamp"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_sales = (
        valid_purchase_dates.groupby("purchase_month", as_index=False)
        .agg(
            item_revenue=("price", "sum"),
            freight_value=("freight_value", "sum"),
            order_items=("order_id", "size"),
            unique_orders=("order_id", "nunique"),
        )
        .sort_values("purchase_month")
    )

    # Kategori produk berdasarkan dim_products.
    category_column = "product_category_name_english"
    if category_column in products.columns:
        product_category = products[
            ["product_id", category_column]
        ].drop_duplicates(subset=["product_id"])

        product_fact = fact.merge(
            product_category,
            on="product_id",
            how="left",
            validate="many_to_one",
        )

        top_categories = (
            product_fact.groupby(category_column, dropna=False, as_index=False)
            .agg(
                item_revenue=("price", "sum"),
                order_items=("order_id", "size"),
                unique_orders=("order_id", "nunique"),
            )
            .sort_values("item_revenue", ascending=False)
            .head(10)
        )
    else:
        top_categories = pd.DataFrame(
            columns=[
                category_column,
                "item_revenue",
                "order_items",
                "unique_orders",
            ]
        )
        print(
            "WARNING: Kolom product_category_name_english tidak ditemukan; "
            "analisis kategori dilewati."
        )

    # Seller dengan nilai item revenue terbesar.
    seller_fact = fact.merge(
        sellers[["seller_id", "seller_city", "seller_state"]],
        on="seller_id",
        how="left",
        validate="many_to_one",
    )

    top_sellers = (
        seller_fact.groupby(
            ["seller_id", "seller_city", "seller_state"],
            dropna=False,
            as_index=False,
        )
        .agg(
            item_revenue=("price", "sum"),
            order_items=("order_id", "size"),
            unique_orders=("order_id", "nunique"),
        )
        .sort_values("item_revenue", ascending=False)
        .head(10)
    )

    # Top produk berdasarkan nilai item revenue.
    top_products = (
        fact.groupby("product_id", as_index=False)
        .agg(
            item_revenue=("price", "sum"),
            order_items=("order_id", "size"),
            unique_orders=("order_id", "nunique"),
        )
        .sort_values("item_revenue", ascending=False)
        .head(10)
    )

    # Simpan hasil untuk dokumentasi dan dashboard.
    summary.to_csv(OUTPUT_PATH / "business_metrics_summary.csv", index=False)
    monthly_sales.to_csv(OUTPUT_PATH / "monthly_sales.csv", index=False)
    top_categories.to_csv(OUTPUT_PATH / "top_categories.csv", index=False)
    top_sellers.to_csv(OUTPUT_PATH / "top_sellers.csv", index=False)
    top_products.to_csv(OUTPUT_PATH / "top_products.csv", index=False)

    print("\nKEY BUSINESS METRICS")
    print("-" * 70)
    for _, row in summary.iterrows():
        value = row["value"]
        if pd.isna(value):
            formatted = "N/A"
        elif "(%)" in row["metric"]:
            formatted = f"{value:,.2f}%"
        elif "Average items" in row["metric"]:
            formatted = f"{value:,.2f}"
        elif "days" in row["metric"].lower():
            formatted = f"{value:,.2f} days"
        else:
            formatted = f"R$ {value:,.2f}" if (
                "revenue" in row["metric"].lower()
                or "freight" in row["metric"].lower()
                or "value" in row["metric"].lower()
            ) else f"{value:,.0f}"
        print(f"{row['metric']}: {formatted}")

    print("\nTOP 10 CATEGORIES BY ITEM REVENUE")
    print(top_categories.to_string(index=False))

    print("\nTOP 10 SELLERS BY ITEM REVENUE")
    print(top_sellers.to_string(index=False))

    print("\nTOP 10 PRODUCTS BY ITEM REVENUE")
    print(top_products.to_string(index=False))

    print("\nMONTHLY SALES PREVIEW")
    print(monthly_sales.head(10).to_string(index=False))

    print("\nOUTPUT FILES")
    for path in sorted(OUTPUT_PATH.glob("*.csv")):
        print(f"- {path}")

    print("\nCatatan:")
    print("- Item revenue = SUM(price), tidak termasuk ongkir.")
    print("- Total termasuk ongkir = SUM(price) + SUM(freight_value).")
    print("- AOV dihitung dari item revenue / jumlah order unik.")
    print("- Late delivery rate dihitung pada level order yang delivered.")
    print("- Top product memakai product_id karena dimensi tidak memuat nama produk.")
    print("=" * 70)


if __name__ == "__main__":
    main()
