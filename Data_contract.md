# Olist Data Platform — Data Contract

**Project:** Olist Data Engineering  
**Architecture:** Medallion Architecture (Bronze → Silver → Gold)  
**Storage Format:** Parquet  
**Processing Engine:** Apache Spark 3.5.0  
**Database:** PostgreSQL  
**Version:** 1.0  
**Last Updated:** 20 December 2026

---

## 1. Purpose

This document defines the data contracts for the Olist Data Engineering Platform.

The data contract establishes:
- Data structure and schema expectations.
- Data quality requirements.
- Primary and foreign key constraints.
- Data transformation expectations.
- Data availability and consumption standards.

The objective is to ensure data consistency, reliability, and integrity throughout the data pipeline.

## 2. Data Architecture

The platform implements a Medallion Architecture consisting of three layers:

| Layer | Purpose | Storage |
|---|---|---|
| Bronze | Raw data ingestion from source CSV files | Parquet |
| Silver | Cleaned, standardized, and validated data | Parquet |
| Gold | Business-ready analytical datasets | Parquet |

### Data Flow

```text
Olist Source CSV
      |
      v
  BRONZE LAYER
  Raw Data Ingestion
      |
      v
  SILVER LAYER
  Data Cleaning & Validation
      |
      v
   GOLD LAYER
  Business Aggregation
      |
      v
   PostgreSQL
      |
      v
  Analytics & Reporting
```

## 3. General Data Standards

| Attribute | Standard |
|---|---|
| Naming Convention | snake_case |
| Date Format | YYYY-MM-DD |
| Timestamp Format | Timestamp |
| Numeric Data | Integer / Decimal / Double |
| Boolean Data | Boolean |
| Null Handling | Explicit validation |
| Duplicate Handling | Based on business keys |
| Storage Format | Parquet |
| Encoding | UTF-8 |

## 4. Bronze Layer Contract

### 4.1 Purpose

The Bronze layer stores raw source data ingested from Olist CSV datasets.

### 4.2 Contract Rules

1. Preserve original source columns.
2. Preserve original source values wherever possible.
3. Add ingestion metadata when implemented.
4. Do not perform business-level aggregations.
5. Maintain source traceability.

### 4.3 Expected Datasets

| Dataset | Description |
|---|---|
| bronze_customers | Raw customer records |
| bronze_geolocation | Raw geolocation records |
| bronze_order_items | Raw order item transactions |
| bronze_order_payments | Raw order payment records |
| bronze_order_reviews | Raw order review records |
| bronze_orders | Raw order transactions |
| bronze_products | Raw product records |
| bronze_sellers | Raw seller records |
| bronze_category_translation | Product category translations |

## 5. Silver Layer Contract

### 5.1 Purpose

The Silver layer contains cleaned, standardized, and validated datasets.

### 5.2 Contract Rules

1. Remove duplicate records based on appropriate business keys.
2. Standardize column names and data types.
3. Handle missing and invalid values.
4. Validate primary key uniqueness.
5. Validate referential integrity where applicable.
6. Standardize date and timestamp fields.
7. Preserve business-relevant records.

### 5.3 Expected Datasets

| Dataset | Primary Key | Description |
|---|---|---|
| silver_customers | customer_id | Clean customer records |
| silver_geolocation | geolocation_zip_code_prefix | Clean geolocation records |
| silver_order_items | order_id + order_item_id | Clean order item transactions |
| silver_order_payments | order_id + payment_sequential | Clean payment transactions |
| silver_order_reviews | review_id | Clean customer reviews |
| silver_orders | order_id | Clean order transactions |
| silver_products | product_id | Clean product records |
| silver_sellers | seller_id | Clean seller records |
| silver_category_translation | product_category_name | Standardized category translations |

### 5.4 Data Quality Requirements

| Check | Requirement |
|---|---|
| Primary Key | No duplicate keys |
| Required Fields | No unexpected null values |
| Data Types | Match defined schema |
| Referential Integrity | Valid related records |
| Date Validation | Valid date and timestamp values |
| Numeric Validation | No invalid negative values where prohibited |

## 6. Gold Layer Contract

### 6.1 Purpose

The Gold layer provides business-ready datasets for analytics, reporting, and decision-making.

### 6.2 Expected Datasets

| Dataset | Description | Business Purpose |
|---|---|---|
| gold_sales | Aggregated sales performance | Revenue analysis |
| gold_products | Product performance metrics | Product analytics |
| gold_customers | Customer-level analytical data | Customer analytics |
| gold_customer_segmentation | Customer segmentation | Customer behavior analysis |
| gold_sellers | Seller performance metrics | Seller analytics |

### 6.3 Business Definitions

#### gold_sales

Contains aggregated sales metrics.

Expected metrics may include:
- Total orders.
- Total sales.
- Total revenue.
- Average order value.
- Sales by period.

#### gold_products

Contains product-level analytical metrics.

Expected metrics may include:
- Product identification.
- Total units sold.
- Total sales.
- Product performance indicators.

#### gold_customers

Contains customer-level analytical information.

Expected metrics may include:
- Customer identification.
- Total orders.
- Total spending.
- Customer activity indicators.

#### gold_customer_segmentation

Contains customer segmentation based on purchasing behavior.

Expected attributes may include:
- Customer identification.
- Customer segment.
- Purchase frequency.
- Monetary value.
- Recency metrics.

#### gold_sellers

Contains seller-level performance information.

Expected metrics may include:
- Seller identification.
- Total orders.
- Total products sold.
- Total sales.
- Seller performance indicators.

## 7. Data Quality and Validation

The pipeline must validate datasets at each processing stage.

### 7.1 Validation Rules

| Rule ID | Validation | Expected Result |
|---|---|---|
| DQ-001 | Primary key uniqueness | PASS |
| DQ-002 | Required field completeness | PASS |
| DQ-003 | Data type consistency | PASS |
| DQ-004 | Duplicate record validation | PASS |
| DQ-005 | Referential integrity | PASS |
| DQ-006 | Invalid numeric values | PASS |
| DQ-007 | Date format validation | PASS |
| DQ-008 | Gold dataset row count validation | PASS |

### 7.2 Expected Gold Dataset Row Counts

The following values represent the current project validation baseline.

| Dataset | Expected Rows |
|---|---:|
| gold_sales | 24 |
| gold_products | 32,951 |
| gold_sellers | 3,095 |
| gold_customers | 99,441 |

**Note:** These counts are validation baselines, not permanent schema constraints. Changes to source data or transformation logic may require updating the baseline.

## 8. Data Availability and Consumption

| Layer | Consumer | Access Purpose |
|---|---|---|
| Bronze | Data Engineers | Raw data inspection |
| Silver | Data Engineers / Analysts | Clean data processing |
| Gold | Analysts / BI Tools | Business analytics |
| PostgreSQL | Analytics Applications | Query and reporting |

Gold datasets are intended to be the primary source for downstream analytical consumption.

## 9. Failure Handling

The pipeline must handle data quality and processing failures appropriately.

| Scenario | Expected Action |
|---|---|
| Missing source file | Stop ingestion and report error |
| Schema mismatch | Reject or quarantine invalid data |
| Duplicate records | Apply defined deduplication rules |
| Invalid records | Quarantine or handle according to rules |
| Transformation failure | Log error and stop dependent tasks |
| PostgreSQL loading failure | Report failure and support retry |

## 10. Change Management

Any modification to the data contract must be documented.

Changes include:
- Adding or removing columns.
- Changing data types.
- Changing primary keys.
- Changing business definitions.
- Changing transformation logic.
- Changing data quality thresholds.

### Versioning

| Version | Description |
|---|---|
| 1.0 | Initial data contract documentation |

## 11. Ownership and Responsibilities

| Role | Responsibility |
|---|---|
| Data Engineer | Pipeline development and maintenance |
| Data Engineer | Data quality validation |
| Data Engineer | Schema management |
| Data Analyst | Business metric validation |
| Data Consumer | Responsible data consumption |

## 12. Contract Compliance

A dataset is considered contract-compliant when:

1. Its schema matches the agreed structure.
2. Required data quality checks pass.
3. Primary key constraints are satisfied.
4. Referential integrity requirements are met.
5. Business definitions are consistent.
6. The dataset is successfully stored in its designated layer.

---

**Document Owner:** Olist Data Engineering Project  
**Document Status:** Initial Version 1.0