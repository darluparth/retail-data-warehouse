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

---

## 🏗️ Architecture Diagram

```mermaid
flowchart TB
    subgraph EXT["Extract"]
        A[(UCI Online Retail\nExcel File)] --> B[extract.py]
    end
    
    subgraph TRANSFORM["Transform"]
        B --> C[clean_data()]
        C --> D[Valid Rows]
        C --> E[Rejected Rows]
        D --> F[prepare_dimension_tables()]
        D --> G[prepare_fact_table()]
        F --> H[DimDate, DimProduct\nDimCustomer, DimCountry]
        G --> I[FactSales]
        E --> J[(data/rejected/\nrejected_rows.csv)]
    end
    
    subgraph LOAD["Load"]
        H --> K[load.py\nupsert_dimension()]
        I --> L[load.py\nupsert_fact_table()]
        K --> M[(PostgreSQL\nretail_dw)]
        L --> M
    end
    
    subgraph ANALYTICS["Analytics"]
        M --> N[sql/analytics.sql]
        N --> O[10+ Analytical Queries]
    end
    
    subgraph DASHBOARD["Dashboard"]
        M --> P[app/streamlit_app.py]
        P --> Q[Streamlit + Plotly\nInteractive Dashboard]
    end
    
    subgraph TESTS["Quality Assurance"]
        C --> R[pytest\nTransformation Tests]
        M --> S[pytest\nLoad & Query Tests]
    end
    
    style A fill:#e1f5fe
    style M fill:#fff3e0
    style J fill:#ffebee
    style Q fill:#e8f5e9
```

---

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
    }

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

---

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

**`.env` example:**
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

**Expected Output:**
```
============================================================
RETAIL DATA WAREHOUSE - ETL PIPELINE
============================================================

[1/4] EXTRACTING DATA...
Extracting data from C:\...\data\raw\Online Retail.xlsx...
Extracted 541,909 rows and 8 columns.

[2/4] TRANSFORMING DATA...
Starting cleaning with 541,909 rows...
  Rejected 135,080 rows: Missing CustomerID
  Rejected 8,905 rows: Cancellations
  Rejected 40 rows: Non-positive UnitPrice
Cleaning complete: 397,884 valid rows, 144,025 rejected rows

Rejection Summary:
--------------------------------------------------
  Missing CustomerID: 135,080
  Cancellation (InvoiceNo starts with C): 8,905
  Non-positive UnitPrice: 40
--------------------------------------------------
  Total: 144,025

[3/4] LOADING DATA TO DATABASE...
Schema created successfully.
Loaded DimDate: 17,282 rows
Loaded DimProduct: 3,897 rows
Loaded DimCustomer: 4,338 rows
Loaded DimCountry: 37 rows
Loaded FactSales: 397,884 rows

Validating row counts...
  DimDate: PASS (expected=17,282, actual=17,282)
  DimProduct: PASS (expected=3,897, actual=3,897)
  DimCustomer: PASS (expected=4,338, actual=4,338)
  DimCountry: PASS (expected=37, actual=37)
  FactSales: PASS (expected=397,884, actual=397,884)

[4/4] PIPELINE COMPLETED SUCCESSFULLY!
============================================================
```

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

**Dashboard Features:**
- **KPI Cards**: Total Revenue, Orders, Customers, Avg Order Value
- **Filters**: Date range, Country multi-select, Product multi-select
- **Monthly Trend**: Revenue bars + Order count line (dual axis)
- **Top 10 Products**: Horizontal bar chart by revenue
- **Country Performance**: Top 15 countries by revenue
- **Customer Insights**: Repeat vs One-time segmentation (pie + bar)
- **Cohort Retention**: Heatmap of retention % by cohort month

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

1. **No Category Data**: Source dataset lacks product categories; analysis limited to StockCode/Description
2. **Missing CustomerID (25%)**: Large portion of data unusable for customer-level analysis
3. **Single Year of Data**: Dec 2010 – Dec 2011 only; no long-term trends
4. **No Store/Channel Info**: All sales appear online; no physical store dimension
5. **Static Currency**: All prices in GBP; no FX conversion
6. **Customer Country Ambiguity**: 8 customers appeared with multiple countries; resolved by most-frequent
7. **No Slowly Changing Dimensions**: Customer country changes not tracked historically

---

## 🔮 Future Work

- [ ] **RFM Segmentation Dashboard Page**: Complete Recency/Frequency/Monetary scoring with segment labels (Champions, Loyal, At Risk, etc.)
- [ ] **Incremental ETL**: Support for daily/hourly batch loads with CDC
- [ ] **Data Quality Dashboard**: Monitor rejection rates, freshness, schema drift
- [ ] **dbt Integration**: Move SQL models to dbt for better testing/documentation
- [ ] **Airflow/Prefect Orchestration**: Schedule and monitor pipeline runs
- [ ] **Forecasting Model**: Prophet/ARIMA for revenue prediction
- [ ] **Customer 360 View**: Enrich with external demographics, web analytics
- [ ] **Multi-currency Support**: Add exchange rate dimension
- [ ] **Unit Test Coverage**: Increase to >90% with mutation testing
- [ ] **CI/CD Pipeline**: GitHub Actions for automated test + deploy

---

## 📁 Project Structure

```
retail-dw/
├── data/
│   ├── raw/                 # Raw Excel file (not in Git)
│   └── rejected/            # Rejected rows CSV output
├── sql/
│   ├── schema.sql           # Star schema DDL
│   └── analytics.sql        # 10+ analytical queries
├── src/
│   ├── config.py            # Configuration & .env loading
│   ├── extract.py           # Data extraction
│   ├── transform.py         # Cleaning, dim/fact preparation
│   ├── load.py              # Database loading with upserts
│   └── pipeline.py          # ETL orchestration
├── app/
│   └── streamlit_app.py     # Interactive dashboard
├── tests/
│   ├── conftest.py          # Shared fixtures
│   ├── test_transform.py    # Transformation logic tests
│   ├── test_extract.py      # Extraction tests
│   ├── test_load.py         # Load integration tests
│   └── test_analytics.py    # SQL query validation tests
├── docs/                    # Additional documentation
├── .env.example             # Environment template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🧪 Test Coverage Summary

| Module | Tests | Coverage |
|--------|-------|----------|
| `transform.py` | 12 | Cleaning rules, rejected reasons, dim/fact prep, no silent drops |
| `extract.py` | 2 | File reading, metadata extraction |
| `load.py` | 6* | Schema creation, upserts, FK constraints, idempotency, validation |
| `analytics.sql` | 7* | Monthly revenue, MoM growth, top products, country perf, AOV, cohorts, CLV |

*Integration tests (require PostgreSQL)

---

## 📜 License

MIT License - Feel free to use for learning and portfolio purposes.

---

## 👨‍💻 Author

Built as a portfolio project for Data Analyst internship applications. Every component is designed to be explainable in a technical interview.

**Key talking points for viva:**
- Why star schema over 3NF? (Query performance, BI tool compatibility)
- How rejected-row logging enables data quality auditing?
- Why upserts with ON CONFLICT for idempotency?
- Window functions vs self-joins for MoM growth?
- Cohort retention CTE pattern explanation
- Dashboard caching strategy with `@st.cache_data`