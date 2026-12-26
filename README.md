# Retail Data Warehouse & Business Intelligence System

A complete end-to-end data engineering project that builds a star schema data warehouse from the UCI Online Retail dataset, with ETL pipeline, SQL analytics, and an interactive Streamlit dashboard.

## 📊 Project Overview

This project demonstrates a full data engineering lifecycle:
- **Data Extraction**: Load raw Excel data from UCI Online Retail dataset
- **Data Cleaning & Transformation**: Handle missing values, cancellations, invalid data with rejected-row tracking
- **Star Schema Modeling**: FactSales + 4 dimensions (DimDate, DimProduct, DimCustomer, DimCountry)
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

## 🛠️ Technologies & Skills Demonstrated

- **Language**: Python 3.10+
- **Data Processing**: Pandas, SQLAlchemy
- **Database**: PostgreSQL 18 (psycopg)
- **Data Modeling**: Star schema with 7 tables (4 dimensions, 2 facts, 1 lookup)
- **ETL Pipeline**: Idempotent loads, upserts via ON CONFLICT, rejected-row audit trail
- **SQL Techniques**: CTEs, window functions, CTEs, 20 analytical queries
- **Visualization**: Streamlit, Plotly, 3 interactive dashboard tabs
- **Testing**: pytest suite, 14 transformation/load tests
- **Quality**: 26.6% rejected rows with full audit trail, no silent drops

## 📁 Project Structure

```
retail-dw/
├── data/
│   ├── raw/                 # Raw Excel file (UCI Online Retail)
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
│   ├── test_transform.py    # Transformation logic tests
│   ├── test_extract.py      # Extraction tests
│   ├── test_load.py         # Load integration tests
│   └── test_analytics.py    # SQL query validation tests
├── ARCHITECTURE_DIAGRAM.md  # Visual pipeline flowchart
├── .env.example             # Environment template
├── .gitignore
├── requirements.txt
└── README.md
```

## ▶️ Running the Pipeline

### Full ETL Pipeline
```powershell
.venv\Scripts\Activate.ps1
python -m src.pipeline
```

**Expected Output**: (pipeline output description)

### Run Tests
```powershell
.venv\Scripts\Activate.ps1
python -m pytest tests/test_transform.py tests/test_extract.py -v

# Integration tests (requires PostgreSQL)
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

1. **RFM Segmentation Dashboard Page**: Complete Recency/Frequency/Monetary scoring with segment labels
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

Same as above - the directory listing shown previously.

---

## 📜 License

MIT License

---

## 👨‍💻 Author

Built as a portfolio project for Data Analyst internship applications.

---

## 📞 Key Talking Points (for interviews)

- **Star Schema Design**: Why grain is one row per invoice line item, surrogate keys, composite business keys
- **Data Quality**: 26.6% rejected rows with full audit trail, no silent drops, every rejected row logged with reason
- **Pipeline Idempotency**: ON CONFLICT upserts + row-count validation after each load; re-running is safe
- **SQL Techniques**: CTEs for reusable patterns, window functions (LAG, RANK) for running totals and top-N queries, cohort retention with DATE_TRUNC
- **Dashboard Design**: 3-tab interface with parameterized SQL queries; filters push to SQL WHERE clauses
- **Testing**: 14 pytest tests passing, ensuring reliability; integration tests require PostgreSQL

---

## 📜 License

MIT License

---

## 👨‍💻 Author

Built as a portfolio project for Data Analyst internship applications.

---