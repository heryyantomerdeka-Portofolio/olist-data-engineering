import subprocess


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


def validate_table(table_name):
    query = (
        f'SELECT COUNT(*) FROM bronze."{table_name}";'
    )

    result = subprocess.run(
        [
            "docker",
            "exec",
            "-u", "postgres",
            "olist-postgres-new",
            "psql",
            "-U", "olist",
            "-d", "olist_data",
            "-t",
            "-A",
            "-c", query
        ],
        capture_output=True,
        text=True,
        check=True
    )

    row_count = int(result.stdout.strip())

    if row_count == 0:
        raise ValueError(
            f"Tabel Bronze {table_name} kosong."
        )

    print(
        f"PASS | {table_name} | {row_count:,} rows"
    )

    return row_count


def main():
    print("=" * 50)
    print("BRONZE VALIDATION")
    print("=" * 50)

    total_rows = 0

    for table in TABLES:
        total_rows += validate_table(table)

    print("-" * 50)
    print(f"Total Bronze Rows: {total_rows:,}")
    print("Overall Status: PASS")


if __name__ == "__main__":
    main()