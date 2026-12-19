
import os
import shutil
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


# Konfigurasi direktori
SILVER_PATH = Path("/opt/olist/data/silver")
SILVER_PATH.mkdir(parents=True, exist_ok=True)


# Konfigurasi PostgreSQL
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "olist-postgres-new")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "olist_data")
POSTGRES_USER = os.getenv("POSTGRES_USER", "olist")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")

if not POSTGRES_PASSWORD:
    raise RuntimeError("POSTGRES_PASSWORD belum diset.")


# Konfigurasi JDBC
JDBC_URL = (
    f"jdbc:postgresql://{POSTGRES_HOST}:"
    f"{POSTGRES_PORT}/{POSTGRES_DB}"
)

JDBC_PROPERTIES = {
    "user": POSTGRES_USER,
    "password": POSTGRES_PASSWORD,
    "driver": "org.postgresql.Driver"
}


# Daftar tabel Bronze
TABLES = [
    "customers",
    "geolocation",
    "orders",
    "order_items",
    "order_payments",
    "order_reviews",
    "products",
    "sellers",
    "category_translation"
]


# Membuat SparkSession
spark = (
    SparkSession.builder
    .appName("Olist-Silver-Transformation")
    .master("local[*]")
    .config(
        "spark.jars.packages",
        "org.postgresql:postgresql:42.7.4"
    )
    .config("spark.sql.shuffle.partitions", "4")
    .config(
        "spark.hadoop.fs.file.impl",
        "org.apache.hadoop.fs.RawLocalFileSystem"
    )
    .getOrCreate()
)


def read_bronze_table(table_name):
    print(f"Membaca tabel Bronze: {table_name}")

    return spark.read.jdbc(
        url=JDBC_URL,
        table=f'bronze."{table_name}"',
        properties=JDBC_PROPERTIES
    )


def clean_string_columns(df):
    for column_name, data_type in df.dtypes:
        if data_type == "string":
            df = df.withColumn(
                column_name,
                F.when(
                    F.trim(F.col(column_name)) == "",
                    None
                ).otherwise(F.trim(F.col(column_name)))
            )

    return df


def convert_data_types(df):
    timestamp_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
        "review_creation_date",
        "review_answer_timestamp"
    ]

    numeric_columns = [
        "price",
        "freight_value",
        "payment_value",
        "payment_installments",
        "review_score",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
        "order_item_id",
        "payment_sequential"
    ]

    for column_name in timestamp_columns:
        if column_name in df.columns:
            df = df.withColumn(
                column_name,
                F.to_timestamp(F.col(column_name))
            )

    for column_name in numeric_columns:
        if column_name in df.columns:
            df = df.withColumn(
                column_name,
                F.col(column_name).cast("double")
            )

    return df


def transform_table(table_name, source_df):
    print(f"\nMemproses tabel: {table_name}")

    # Cleaning data
    cleaned_df = clean_string_columns(source_df)
    cleaned_df = convert_data_types(cleaned_df)

    # Validasi jumlah baris
    row_count = cleaned_df.count()

    if row_count == 0:
        raise ValueError(f"Tabel {table_name} kosong.")

    # Lokasi output
    final_path = SILVER_PATH / table_name
    staging_path = SILVER_PATH / f".{table_name}__staging"
    backup_path = SILVER_PATH / f".{table_name}__backup"

    if staging_path.exists():
        shutil.rmtree(staging_path)

    if backup_path.exists():
        raise RuntimeError(
            f"Backup ditemukan: {backup_path}. "
            "Periksa sebelum melanjutkan."
        )

    try:
        # Menulis hasil Parquet ke staging
        cleaned_df.coalesce(1).write \
            .mode("overwrite") \
            .parquet(str(staging_path))

        # Validasi hasil Parquet
        staged_df = spark.read.parquet(str(staging_path))
        staged_count = staged_df.count()

        if staged_count != row_count:
            raise ValueError(
                f"Jumlah baris tidak cocok untuk {table_name}: "
                f"{row_count} vs {staged_count}"
            )

        # Backup hasil sebelumnya
        if final_path.exists():
            final_path.rename(backup_path)

        try:
            staging_path.rename(final_path)

        except Exception:
            if backup_path.exists():
                backup_path.rename(final_path)
            raise

        # Hapus backup setelah berhasil
        if backup_path.exists():
            shutil.rmtree(backup_path)

        print(
            f"SUCCESS | {table_name} | "
            f"{staged_count:,} rows"
        )

        return {
            "table": table_name,
            "rows": staged_count,
            "status": "SUCCESS"
        }

    except Exception:
        if staging_path.exists():
            shutil.rmtree(staging_path)
        raise


# Menjalankan pipeline Bronze ke Silver
try:
    results = []

    for table in TABLES:
        source_df = read_bronze_table(table)

        result = transform_table(
            table,
            source_df
        )

        results.append(result)

    # Ringkasan hasil
    print("\n========== SILVER TRANSFORMATION SUMMARY ==========")

    for result in results:
        print(
            f"{result['table']} | "
            f"{result['rows']:,} rows | "
            f"{result['status']}"
        )

    print("\nSilver Transformation selesai.")

finally:
    spark.stop()
    print("SparkSession stopped.")
