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

## How to Run the Project

This section explains how to set up and run the Olist Data Engineering pipeline locally using Docker Compose.

### 1. Prerequisites

Make sure the following tools are installed:

- Docker Desktop
- Docker Compose
- Git
- Google Cloud account (optional, required only for BigQuery integration)

### 2. Clone the Repository

```bash
git clone https://github.com/heryyantomerdeka-Portofolio/olist-data-engineering.git
cd olist-data-engineering
```

### 3. Configure Environment Variables

Create a `.env` file in the project root directory.

Use the following template and adjust the values according to your local environment:

```env
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=your_database
POSTGRES_USER=your_username
POSTGRES_PASSWORD=change_me

AIRFLOW_UID=50000
FERNET_KEY=your_fernet_key
AIRFLOW_POSTGRES_PASSWORD=change_me
AIRFLOW_API_SECRET_KEY=change_me
AIRFLOW_JWT_SECRET=change_me
AIRFLOW_ADMIN_PASSWORD=change_me

JUPYTER_TOKEN=change_me
```

**Important:** Never commit your `.env` file or expose credentials in a public repository.

### 4. Prepare the Source Dataset

Download the Olist Brazilian E-Commerce dataset and place the CSV files in the appropriate local data directory.

The dataset contains nine source tables used by the pipeline.

Ensure the dataset directory matches the volume mappings and file paths configured in the project.

### 5. Start the Docker Environment

Build and start the services:

```bash
docker compose up -d --build
```

Check the running containers:

```bash
docker compose ps
```

View service logs when necessary:

```bash
docker compose logs -f
```

### 6. Access the Development Environment

Once the services are running, access the available interfaces:

- Apache Airflow: `http://localhost:8080`
- JupyterLab: `http://localhost:8888`

Use the credentials and access tokens configured in your `.env` file.

### 7. Run the Data Pipeline

The pipeline follows the Medallion Architecture:

**Bronze Layer**
- Ingest the original Olist source data.
- Store the raw datasets.
- Validate the ingested records.

Notebook: `notebooks/01_bronze_ingestion.ipynb`

**Silver Layer**
- Clean and standardize the source datasets.
- Handle data quality issues.
- Validate data consistency and referential integrity.

Notebook: `notebooks/02_silver_transformation.ipynb`

**Gold Layer**
- Build analytical datasets.
- Create fact and dimension tables.
- Generate business-level aggregations.
- Validate analytical outputs.

Notebook: `notebooks/03_gold_analytics.ipynb`

The notebooks can be executed through JupyterLab. The project also includes Python scripts and an Airflow DAG for pipeline processing and orchestration.

### 8. Validate the Results

Run the available validation scripts to check data quality and analytical consistency.

```bash
python scripts/bronze/validate_bronze.py
python scripts/data_quality/gold_data_quality.py
python scripts/analysis/validate_gold_referential_integrity.py
python scripts/analysis/validate_revenue_reconciliation.py
```

Run these scripts in an environment where their required dependencies, Spark configuration, and data paths are available.

### 9. BigQuery Integration (Optional)

The Gold datasets can be published to Google BigQuery.

The target dataset used in this project is:

- Dataset: `olist_gold`
- Region: `asia-southeast2`

Configure Google Cloud authentication and the required project settings before running the BigQuery publishing process.

### 10. Stop the Environment

To stop the Docker services:

```bash
docker compose down
```

To stop the services and remove their containers and associated Compose networks:

```bash
docker compose down
```

To remove persistent volumes as well, use `docker compose down -v` only when you intentionally want to delete the stored database data.

---

**Note:** The project was developed and validated in a local Docker-based environment. Spark processing runs in local mode inside the Spark Master container rather than on a distributed Spark cluster. Some configuration, credentials, dataset paths, and cloud settings may need to be adjusted when reproducing the project on another machine.