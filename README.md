# Olist E-Commerce Data Engineering Platform

An end-to-end data engineering project that builds an automated data pipeline for Brazilian Olist e-commerce data using PostgreSQL, Apache Spark, Apache Airflow, Docker, and Google BigQuery.

The project implements a Medallion Architecture (Bronze, Silver, and Gold) to transform raw transactional data into validated analytical datasets.

## Project Overview

This project processes Olist e-commerce data through three data layers:

- **Bronze:** Raw source data stored in PostgreSQL.
- **Silver:** Cleaned and standardized datasets transformed using PySpark and stored in Parquet format.
- **Gold:** Business-ready analytical datasets and dimensional models stored in Parquet format and published to Google BigQuery.

Apache Airflow orchestrates the pipeline, while data quality checks validate the final analytical outputs.

## Architecture

```text
              Olist Dataset
                    |
                    v
          PostgreSQL (Bronze)
                    |
                    v
             Apache Airflow
                    |
                    v
           Bronze Validation
                    |
                    v
          Apache Spark / PySpark
                    |
                    v
             Silver Layer
              (Parquet)
                    |
                    v
          Gold Transformation
                    |
                    v
              Gold Layer
              (Parquet)
                    |
                    v
          Gold Data Quality
                    |
                    v
             Google BigQuery
                    |
                    v
          Analytical Datasets
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and validation |
| PostgreSQL 16 | Bronze data storage |
| Apache Spark 3.5.0 | Silver data transformation |
| Apache Airflow 3.3.1 | Pipeline orchestration |
| Docker Compose | Containerized infrastructure |
| Pandas | Data analysis and processing |
| Apache Parquet | Columnar data storage |
| Google BigQuery | Analytical data warehouse |
| Git & GitHub | Version control and project documentation |

## Data Pipeline

The Airflow DAG is named `olist_gold_transformation`.

The pipeline consists of four sequential tasks:

1. `validate_bronze`
2. `silver_transformation`
3. `gold_transformation`
4. `gold_data_quality`

All four tasks completed successfully in the validated execution.

## Bronze Layer

Nine source tables are stored in PostgreSQL.

| Table | Rows |
|---|---:|
| customers | 99,441 |
| geolocation | 1,000,163 |
| orders | 99,441 |
| order_items | 112,650 |
| order_payments | 103,886 |
| order_reviews | 99,224 |
| products | 32,951 |
| sellers | 3,095 |
| category_translation | 71 |
| **Total** | **1,550,922** |

## Silver Layer

The Silver transformation uses PySpark to:

- Read source tables from PostgreSQL.
- Clean and standardize string columns.
- Convert data types.
- Preserve source row counts.
- Write transformed datasets in Parquet format.

All nine Silver tables passed row-count validation, with a total of 1,550,922 rows.

## Gold Layer

The Gold layer contains ten analytical datasets.

### Business Analytical Tables

| Table | Rows |
|---|---:|
| gold_sales | 24 |
| gold_products | 32,951 |
| gold_sellers | 3,095 |
| gold_customers | 99,441 |
| gold_customer_segmentation | 96,096 |

### Dimensional Model (Star Schema)

| Table | Rows | Type |
|---|---:|---|
| dim_customers | 99,441 | Dimension |
| dim_products | 32,951 | Dimension |
| dim_sellers | 3,095 | Dimension |
| dim_date | 634 | Dimension |
| fact_order_items | 112,650 | Fact |

The fact table uses a composite primary key consisting of `order_id` and `order_item_id`.

All ten Gold tables passed the final data quality checks.

## Data Quality & Validation

The project implements several validation processes:

- Bronze source table validation.
- Silver row-count consistency checks.
- Gold table completeness checks.
- Primary key uniqueness and null checks.
- Foreign key referential integrity checks.
- Fact table monetary value validation.
- Delivery logic validation.
- Silver-to-Gold revenue reconciliation.

### Revenue Reconciliation

| Metric | Silver | Gold |
|---|---:|---:|
| Item Revenue | R$ 13,591,643.70 | R$ 13,591,643.70 |
| Freight Value | R$ 2,251,909.54 | R$ 2,251,909.54 |

**Result:** Both revenue and freight values reconciled with zero difference.

## Business Metrics

Selected analytical findings from the Gold layer:

| Metric | Result |
|---|---:|
| Item Revenue | R$ 13,591,643.70 |
| Freight Revenue | R$ 2,251,909.54 |
| Total Revenue Including Freight | R$ 15,843,553.24 |
| Unique Orders in Fact Table | 98,666 |
| Order Items | 112,650 |
| Average Order Value (Item Revenue) | R$ 137.75 |
| Average Items per Order | 1.14 |
| Late Delivery Rate | 8.11% |
| Average Delivery Time | 12.56 days |

## Google BigQuery

All ten Gold analytical tables were uploaded to Google BigQuery.

- Dataset: `olist_gold`
- Region: `asia-southeast2` (Jakarta)
- Tables: 10 Gold datasets

BigQuery serves as the analytical warehouse destination for the transformed datasets.

## Project Structure

```text
Proyek-DE/
│
├── config/
├── dags/
│   └── gold_transformation_dag.py
│
├── docker/
│
├── docs/
│
├── notebooks/
│
├── plugins/
│
├── scripts/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   ├── data_quality/
│   └── analysis/
│
├── docker-compose.yaml
├── .gitignore
└── README.md
```

Raw data, generated datasets, logs, and environment credentials are excluded from version control.

## Project Status

- [x] Bronze data ingestion into PostgreSQL
- [x] Bronze data validation
- [x] Silver transformation using PySpark
- [x] Gold analytical transformations
- [x] Dimensional modeling (Star Schema)
- [x] Gold data quality validation
- [x] Primary and foreign key validation
- [x] Revenue reconciliation
- [x] Airflow pipeline orchestration
- [x] Gold datasets published to BigQuery

## Implementation Notes

The Silver transformation currently runs in Spark local mode inside the Spark Master container to ensure reliable writes to the Windows-mounted data directory.

Although a Spark Master and Worker are included in the Docker infrastructure, the current Silver transformation is not executing as a distributed Spark cluster workload.

---

**Project:** Olist E-Commerce Data Engineering Platform  
**Architecture:** Medallion Architecture (Bronze → Silver → Gold)  
**Focus:** Data Engineering, Data Quality, Data Modeling, and Data Warehousing