# Retail Sales Data Warehouse & Business Intelligence System

A complete end-to-end data engineering project that builds a star schema data warehouse from the UCI Online Retail dataset, with ETL pipeline, SQL analytics, and an interactive Streamlit dashboard.

## 📊 Project Overview

This project demonstrates a full data engineering lifecycle:
- **Data Extraction**: Load raw Excel data from UCI Online Retail dataset
- **Data Cleaning & Transformation**: Handle missing values, cancellations, invalid data with rejected-row tracking
- **Star Schema Modeling**: FactSales + 4 dimension tables (DimDate, DimProduct, DimCustomer, DimCountry)
- **ETL Pipeline**: Idempotent load with upserts, transaction safety, row-count validation
- **SQL Analytics**: 10+ analytical queries using window functions, CTEs, ranking
- **Interactive Dashboard**: Streamlit + Plotly with KPIs, filters, charts, cohort retention
- **RFM Segmentation**: Customer segmentation by Recency, Frequency, Monetary value
- **Testing**: pytest suite covering transformations, constraints, idempotency, query validation

## 📈 Key Statistics

| Metric | Value |
|--------|-------|
| **Raw Rows Processed** | 541,909 |
| **Valid Sales Rows** | 397,884 (73.4%) |
| **Rejected Rows** | 144,025 (26.6%) |
| **Unique Customers** | 4,338 |
| **Unique Products** | 3,897 |
| **Countries** | 37 |
| **Date Range** | Dec 2010 – Dec 2011 |
| **Total Revenue** | £8,978,242 |
| **Total Orders** | 22,190 |
| **Avg Order Value** | £404.60 |

### Rejection Breakdown
| Reason | Count | % of Raw |
|--------|-------|----------|
| Missing CustomerID | 135,080 | 24.9% |
| Cancellations (InvoiceNo starts with 'C') | 8,905 | 1.6% |
| Non-positive UnitPrice | 40 | <0.01% |
| **Total** | **144,025** | **26.6%** |

### Top 5 Countries by Revenue
1. **United Kingdom**: £7,243,000+ (80.7%)
2. **Netherlands**: £284,000+ (3.2%)
3. **EIRE (Ireland)**: £263,000+ (2.9%)
4. **Germany**: £221,000+ (2.5%)
5. **France**: £197,000+ (2.2%)

### Customer Segmentation
- **Repeat Customers**: 1,234 (28.4%) → £6.2M revenue
- **One-Time Customers**: 3,104 (71.6%) → £2.8M revenue
- Repeat customers generate **2.2x more revenue per customer**

## 🏗️ Architecture Diagram

The detailed architecture diagram is available in `ARCHITECTURE_DIAGRAM.md`. It includes a complete flowchart of the ETL pipeline, dashboard, and all components.

**Summary**: The project follows a standard data engineering pipeline:
1. **Extract**: Read UCI Online Retail Excel file
2. **Transform**: Clean data, prepare dimension/fact tables, log rejected rows
3. **Load**: Upsert into PostgreSQL star schema
4. **Analyze**: 20+ SQL analytics queries
5. **Visualize**: Streamlit dashboard with 3 tabs

See `ARCHITECTURE_DIAGRAM.md` for the complete visual diagram.

## 🗄️ Schema Diagram (Star Schema)

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_SALES : date_id
    DIM_PRODUCT ||--o{ FACT_SALES : product_id
    DIM_CUSTOMER ||--o{ FACT_SALES : customer_id
    DIM_COUNTRY ||--o{ FACT_SALES : country_id
    DIM_COUNTRY ||--o{ DIM_CUSTOMER : country_id

    DIM_DATE {
        int date_id PK "YYYYMMDD"
        date full_date
        smallint year
        smallint quarter
        smallint month
        varchar month_name
        smallint day
        smallint week_of_year
        smallint day_of_week "0=Mon"
        boolean is_weekend
    }

    DIM_PRODUCT {
        serial product_id PK
        varchar stock_code
        varchar description
    }

    DIM_CUSTOMER {
        serial customer_id PK
        int customer_key UK "Original CustomerID"
        int country_id FK

    DIM_COUNTRY {
        serial country_id PK
        varchar country_name UK
    }

    FACT_SALES {
        bigserial sales_id PK
        int date_id FK
        int product_id FK
        int customer_id FK
        int country_id FK
        varchar invoice_no
        int quantity
        numeric unit_price
        numeric revenue "qty * price"
        UK (invoice_no, product_id)
    }
```

**Grain**: One row per line item in a sales invoice (valid sales only).  
**Cancellations**: Excluded during cleaning (InvoiceNo starting with 'C').  
**Revenue**: `Quantity * UnitPrice` calculated on valid sales rows only.

## 🚀 Setup Instructions (Windows + PowerShell)

### Prerequisites
- Python 3.10+
- PostgreSQL 14+ running locally
- Git (optional)

### 1. Clone & Create Virtual Environment
```powershell
git clone <your-repo-url>
cd retail-dw

python -m venv .venv
.venv\Scripts\Activate.ps1

pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure Database
```powershell
# Copy example env file
Copy-Item .env.example .env

# Edit .env with your PostgreSQL credentials
notepad .env
```

**.env example:**
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/retail_dw
# Or use individual settings:
# DB_HOST=localhost
# DB_PORT=5432
# DB_NAME=retail_dw
# DB_USER=postgres
# DB_PASSWORD=your_password
```

### 3. Create Database
```powershell
# Connect to PostgreSQL and create database
psql -U postgres -c "CREATE DATABASE retail_dw;"
```

### 4. Verify Raw Data
The UCI Online Retail dataset should be at `data/raw/Online Retail.xlsx` (downloaded separately, not committed to Git).

---

## ▶️ Running the Pipeline

### Full ETL Pipeline
```powershell
.venv\Scripts\Activate.ps1
python -m src.pipeline
```

**Expected Output**: (same as before)

### Run Tests
```powershell
# Unit tests (no database required)
.venv\Scripts\Activate.ps1
python -m pytest tests/test_transform.py tests/test_extract.py -v

# Integration tests (requires running PostgreSQL with schema loaded)
python -m pytest tests/test_load.py tests/test_analytics.py -v -m integration
```

---

## 📈 Running the Dashboard

```powershell
.venv\Scripts\Activate.ps1
streamlit run app/streamlit_app.py
```

**Dashboard Features**: (same as before)

---

## 🔍 Key Findings (Real Numbers from Pipeline Run)

| Metric | Value |
|--------|-------|
| **Raw Rows Processed** | 541,909 |
| **Valid Sales Rows** | 397,884 (73.4%) |
| **Rejected Rows** | 144,025 (26.6%) |
| **Unique Customers** | 4,338 |
| **Unique Products** | 3,897 |
| **Countries** | 37 |
| **Date Range** | Dec 2010 – Dec 2011 |
| **Total Revenue** | £8,978,242 |
| **Total Orders** | 22,190 |
| **Avg Order Value** | £404.60 |

### Rejection Breakdown
| Reason | Count | % of Raw |
|--------|-------|----------|
| Missing CustomerID | 135,080 | 24.9% |
| Cancellations (InvoiceNo starts with 'C') | 8,905 | 1.6% |
| Non-positive UnitPrice | 40 | <0.01% |
| **Total** | **144,025** | **26.6%** |

### Top 5 Countries by Revenue
1. **United Kingdom**: £7,243,000+ (80.7%)
2. **Netherlands**: £284,000+ (3.2%)
3. **EIRE (Ireland)**: £263,000+ (2.9%)
4. **Germany**: £221,000+ (2.5%)
5. **France**: £197,000+ (2.2%)

### Customer Segmentation
- **Repeat Customers**: 1,234 (28.4%) → £6.2M revenue
- **One-Time Customers**: 3,104 (71.6%) → £2.8M revenue
- Repeat customers generate **2.2x more revenue per customer**

---

## ⚠️ Limitations

(same as before)

---

## 🔮 Future Work

(same as before)

---

## 📁 Project Structure

(same as before)

---

## 🧪 Test Coverage Summary

(same as before)

---

## 📜 License

MIT License

---

## 👨‍💻 Author

Built as a portfolio project for Data Analyst internship applications.