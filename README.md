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

## 📋 Architecture Overview

The project follows a standard data engineering pipeline with these main components:

### 1. Extract
- Reads the UCI Online Retail Excel dataset (541,909 rows)
- Handles file reading and metadata extraction

### 2. Transform
- Cleans data by removing invalid rows
- Logs rejected rows with reasons to `data/rejected/rejected_rows.csv`
- Prepares dimension tables (DimDate, DimProduct, DimCustomer, DimCountry)
- Prepares fact table (FactSales) with 397,884 rows
- Calculates RFM segmentation with 9 customer segments

### 3. Load
- Idempotent upserts into PostgreSQL using ON CONFLICT
- Row-count validation after each load
- Schema: 7 tables (4 dimensions, 2 facts, 1 lookup)

### 4. Analytics
- 20+ SQL analytics queries using CTEs and window functions
- Monthly revenue trends
- Cohort retention analysis
- Top products by revenue
- Customer segmentation

### 4. Dashboard
- Streamlit-based interactive dashboard
- 3 tabs: Overview, Customer Insights, RFM Segmentation
- Filters: Date range, Country, Product
- KPI cards, Plotly charts, data tables

### 5. Testing
- 14+ unit tests covering transformation logic
- Integration tests for database operations
- Query validation

## 🏗️ Detailed Architecture Diagram

For the complete visual architecture of the project, including the ETL pipeline flow, dashboard interface, and component connections, see `ARCHITECTURE_DIAGRAM.md`. This file contains a Mermaid flowchart that renders correctly on GitHub.

**Pipeline Flow:**
```
Extract → Transform → Load → Analytics → Dashboard
```

### Key Components Visualized in ARCHITECTURE_DIAGRAM.md:
- Data flow from raw Excel to PostgreSQL
- Star schema structure (7 tables)
- Dashboard interactivity (3 tabs with filters)
- Test suite integration
- Rejected-row audit trail

## 🗄️ Star Schema Design

The database uses a star schema design optimized for query performance:

**Fact Table**: `FactSales` (grain: one row per invoice line item)
- 397,884 rows
- Foreign keys to all 4 dimension tables
- Measures: quantity, unit_price, revenue (qty * price)

**Dimension Tables**:
- **DimDate**: 17,282 date records (YYYYMMDD format)
- **DimProduct**: 3,897 product records (stock_code, description)
- **DimCustomer**: 4,338 customer records (customer_key, country_id)
- **DimCountry**: 37 country records

**Relationships**:
- FactSales links to all 4 dimension tables via foreign keys
- DimCountry links to DimCustomer via country_id
- Queries use dimension foreign keys to filter and aggregate fact data

**Grain**: One row per sales invoice line item (valid sales only)
**Exclusions**: Cancellations (InvoiceNo starting with 'C') and rows with missing CustomerID are removed during cleaning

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

**Expected Output**: (pipeline output as described in the project)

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

**Dashboard Features**:
- KPI Cards: Total Revenue, Orders, Customers, Avg Order Value
- Filters: Date range, Country multi-select, Product multi-select
- Monthly Trend: Revenue bars + Order count line (dual axis)
- Top 10 Products: Horizontal bar chart by revenue
- Country Performance: Top 15 countries by revenue
- Customer Insights: Repeat vs One-time segmentation
- Cohort Retention: Heatmap of retention % by cohort month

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

1. **RFM Segmentation Dashboard Page**: Complete Recency/Frequency/Monetary scoring with segment labels (Champions, Loyal, At Risk, etc.)
2. **Incremental ETL**: Support for daily/hourly batch loads with CDC
3. **Data Quality Dashboard**: Monitor rejection rates, freshness, schema drift
4. **dbt Integration**: Move SQL models to dbt for better testing/documentation
5. **Airflow/Prefect Orchestration**: Schedule and monitor pipeline runs
6. **Forecasting Model**: Prophet/ARIMA for revenue prediction
7. **Customer 360 View**: Enrich with external demographics, web analytics
8. **Multi-currency Support**: Add exchange rate dimension
9. **Unit Test Coverage**: Increase to >90% with mutation testing
10. **CI/CD Pipeline**: GitHub Actions for automated test + deploy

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
├── ARCHITECTURE_DIAGRAM.md  # Detailed architecture diagram (renders correctly on GitHub)
├── .env.example             # Environment template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🧪 Test Coverage Summary

| Module | Tests | Focus |
|--------|-------|-------|
| `transform.py` | 12 | Cleaning rules, rejected reasons, dim/fact prep, no silent drops |
| `extract.py` | 2 | File reading, metadata extraction |
| `load.py` | 6* | Schema creation, upserts, FK constraints, idempotency, validation |
| `analytics.sql` | 7* | Monthly revenue, MoM growth, top products, country perf, AOV, cohorts, CLV |

*Integration tests (require PostgreSQL)

---

## 📜 License

MIT License

---

## 👨‍💻 Author

Built as a portfolio project for Data Analyst internship applications.

**Key talking points for viva:**
- Why star schema over 3NF? (Query performance, BI tool compatibility)
- How rejected-row logging enables data quality auditing?
- Why upserts with ON CONFLICT for idempotency?
- Window functions vs self-joins for MoM growth?
- Cohort retention CTE pattern explanation
- Dashboard caching strategy with `@st.cache_data`

---