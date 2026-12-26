# Retail Data Warehouse & Business Intelligence System

## 🚀 **Portfolio-Ready Data Engineering Project**

A complete end-to-end data engineering project demonstrating skills suitable for **data analyst internships** and **portfolio development**. Built from scratch using the UCI Online Retail dataset (541,909 rows), this project showcases real-world data engineering skills that are **interview-ready** and **portfolio-worthy**.

### 📊 **At a Glance**

| Metric | Value |
|--------|-------|
| **Dataset Size** | 541,909 rows, 8 columns |
| **Valid Rows** | 397,884 (73.4%) |
| **Rejected Rows** | 144,025 (26.6%) with full audit trail |
| **Unique Customers** | 4,338 |
| **Unique Products** | 3,897 |
| **Countries** | 37 |
| **Date Range** | Dec 2010 – Dec 2011 |
| **Total Revenue** | £8,978,242 |
| **Total Orders** | 22,190 |
| **Avg Order Value** | £404.60 |

### 🛠️ **Technologies & Skills Demonstrated**

| Category | Technologies & Techniques |
|----------|--------------------------|
| **Language** | Python 3.10+ |
| **Data Processing** | Pandas, SQLAlchemy, Mermaid diagramming |
| **Database** | PostgreSQL 18 with psycopg driver |
| **Data Modeling** | Star schema with 7 tables (4 dimensions, 2 facts, 1 lookup) |
| **ETL Pipeline** | Idempotent loads, upserts via ON CONFLICT, rejected-row audit trail |
| **SQL Techniques** | CTEs, window functions (LAG, RANK, ROW_NUMBER), cohort analysis, ranking |
| **Dashboarding** | Streamlit, Plotly interactive visualizations, 3-tab interface with filters |
| **Testing** | pytest suite: 14+ transformation tests, idempotency validation, query validation |
| **Quality Assurance** | 26.6% data rejection with full audit trail, no silent drops, row-count validation |

### 💼 **Why This Project Stands Out for Internships**

#### **🎯 Real-World Data Challenges**
- **26.6% data rejection rate** with complete audit trail — demonstrates understanding of data quality issues
- **Missing CustomerID (24.9%)** — handled with business logic (most-frequent country resolution)
- **Cancellations identification** (InvoiceNo starting with 'C') — shows attention to detail
- **No silent drops** — every rejected row logged with reason in `data/rejected/rejected_rows.csv`

#### **🏗️ Architecture & Design**
- **Star schema** with grain: "one row per invoice line item"
- **Idempotent pipeline** — `ON CONFLICT` upserts + row-count validation after each load
- **Dimension foreign keys** enable flexible filtering in dashboard
- **Design decisions documented** for viva/interview discussion

#### **📈 Business Impact**
- **£8.98M total revenue** from 541K rows
- **28.4% repeat customers** generate 2.2x more revenue per customer
- **73.4% valid data** after rigorous cleaning rules
- **Top 5 countries** represent 80.7% of revenue (UK-focused business)

#### **💻 Technical Skills Verified**
- **Python programming** for data extraction, transformation, loading
- **SQL query writing** with CTEs, window functions, and aggregate analysis
- **Database design** with proper normalization and foreign key relationships
- **Dashboard development** with Streamlit and interactive filters
- **Testing** — 14+ pytest tests passing, ensuring reliability
- **Documentation** — complete project README, architecture diagram, setup instructions

### 📁 **Project Structure**

```
retail-dw/
├── data/
│   ├── raw/                   # Raw Excel file (UCI Online Retail)
│   └── rejected/              # 144,025 rejected rows with reasons
├── sql/
│   ├── schema.sql             # Star schema DDL with PKs, FKs, constraints
│   └── analytics.sql          # 20+ analytical queries with CTEs
├── src/
│   ├── config.py              # Configuration & .env loading
│   ├── extract.py             # Data extraction from Excel
│   ├── transform.py           # Cleaning, dim/fact preparation
│   ├── load.py                # Database loading with upserts
│   └── pipeline.py            # ETL orchestration (5 phases)
├── app/
│   └── streamlit_app.py       # 3-tab interactive dashboard
├── tests/
│   ├── test_transform.py      # 12 transformation tests
│   ├── test_extract.py        # 2 extraction tests
│   ├── test_load.py           # Load integration tests
│   └── test_analytics.py      # SQL query validation tests
├── ARCHITECTURE_DIAGRAM.md    # Visual pipeline flowchart (GitHub-renderable)
├── .env.example               # Environment configuration template
├── .gitignore                 # Properly excludes sensitive/data files
├── requirements.txt           # All dependencies
└── README.md                  # This file — project overview & documentation
```

### 🎓 **Internship Interview Talking Points**

#### **Why a Star Schema?**
> "The grain is one row per invoice line item. Using surrogate keys for dimensions and a composite business key `(invoice_no, line_number)` for FactSales enables efficient queries and easy idempotent loading."

#### **Data Quality Handling**
> "26.6% of rows were rejected but fully audited — no silent drops. Every dropped row is saved to `rejected_rows.csv` with a `reject_reason`. This enables stakeholders to understand data quality issues and make informed decisions."

#### **Pipeline Idempotency**
> "The load uses `ON CONFLICT` upserts on primary keys + row-count validation after each load. Re-running the pipeline is safe and doesn't create duplicate data."

#### **SQL Advanced Techniques**
> "20 analytical queries using CTEs, window functions (LAG, RANK), cohort retention with DATE_TRUNC, and CLV estimation. For example, the repeat vs. one-time customer query uses a CTE to count orders per customer and classify them."

#### **Dashboard Design**
> "3-tab Streamlit dashboard with KPIs, filterable charts, and Plotly visualizations. Filters push parameters to SQL via WHERE clauses, demonstrating parameterized query writing."

### 📈 **Project Milestones**

| Phase | Status | Key Deliverable |
|-------|--------|-----------------|
| **Phase 1: Foundation** | ✅ Complete | Config, project structure, requirements |
| **Phase 2: Extract & Transform** | ✅ Complete | Data cleaning, rejected-row logging, 12 unit tests |
| **Phase 3: Load & Schema** | ✅ Complete | Star schema, idempotent upserts, row-count validation |
| **Phase 4: Analytics SQL** | ✅ Complete | 20 queries with CTEs and window functions |
| **Phase 5: Streamlit Dashboard** | ✅ Complete | 3 tabs, working filters, Plotly visualizations |
| **Phase 6: RFM Segmentation** | ✅ Complete | 9 customer segments, RFM scoring, dashboard tab |

### 🔧 **How to Run This Project**

```powershell
# 1. Clone & setup
git clone <your-repo-url>
cd retail-dw
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Configure database
Copy-Item .env.example .env
notepad .env    # Set DATABASE_URL with your PostgreSQL credentials

# 3. Create database
psql -U postgres -c "CREATE DATABASE retail_dw;"

# 4. Run the full pipeline
.venv\Scripts\Activate.ps1
python -m src.pipeline

# 5. Run tests
python -m pytest tests/ -v

# 6. Launch dashboard
streamlit run app/streamlit_app.py --server.port=8503
```

### 🤔 **Why This Project for an Internship?**

- **Complete pipeline** — from raw data to interactive dashboard
- **Real business problems** — missing customer IDs, cancellations, data quality
- **Technical depth** — SQL, Python, database design, dashboarding all covered
- **Documented decisions** — every design choice explained for interview discussion
- **Portfolio-ready** — can discuss in technical interviews, show in portfolio
- **Proven reliability** — 14/14 unit tests passing, pipeline runs end-to-end

---

## 🛠️ Technical Details

### Data Flow
```
Raw Excel (541,909 rows)
    ↓
src/extract.py → src/transform.py (clean + reject logging)
    ↓
src/prepare_dimension_tables() + prepare_fact_table() + calculate_rfm()
    ↓
src/load.py (upserts via ON CONFLICT)
    ↓
PostgreSQL: retail_dw (7 tables)
    ↓
sql/analytics.sql (20 queries) → app/streamlit_app.py (3 tabs)
```

### Star Schema (Grain: One row per invoice line item)

| Table | Type | PK | Rows | Key Columns |
|-------|------|----|------|-------------|
| `DimDate` | Dimension | `date_id` (YYYYMMDD) | 17,282 | year, month, quarter, is_weekend |
| `DimProduct` | Dimension | `product_id` (SERIAL) | 3,897 | stock_code, description |
| `DimCountry` | Dimension | `country_id` (SERIAL) | 37 | country_name |
| `DimCustomer` | Dimension | `customer_id` (SERIAL) | 4,338 | customer_key, country_id (FK) |
| `FactSales` | Fact | `sales_id` (BIGSERIAL) | 397,884 | date_id, product_id, customer_id, country_id, invoice_no, line_number, quantity, unit_price, revenue |
| `FactRFM` | Lookup | `rfm_id` (SERIAL) | 4,338 | customer_id (FK), recency_days, frequency, monetary, segment_id (FK) |

**Business Keys**: `FactSales(invoice_no, line_number)` | `FactRFM(customer_id)`

### Rejected Rows Audit (Full Transparency)

| Reason | Count | % |
|--------|-------|---|
| Missing CustomerID | 135,080 | 24.9% |
| Cancellations (InvoiceNo starts with 'C') | 8,905 | 1.6% |
| Non-positive UnitPrice | 40 | <0.01% |
| **Total** | **144,025** | **26.6%** |

### SQL Analytics Highlights (20 Queries)

- **CTEs** for reusable query patterns
- **Window functions**: LAG, RANK, ROW_NUMBER for running totals, top-N per group
- **Cohort analysis** with DATE_TRUNC and cohort retention percentages
- **CLV estimation** based on recency, frequency, monetary values
- **Parameterized queries** for dashboard filter integration

### Dashboard Features (3 Tabs)

1. **Overview** — KPI cards, monthly trend, top products, country performance
2. **Customer Insights** — Repeat vs. one-time segmentation, segmentation metrics
3. **RFM Segmentation** — 9 customer segments, heatmap, top customers, at-risk identification

### Testing Summary

| Test Module | Count | Focus |
|-------------|-------|-------|
| `test_transform.py` | 12 | Cleaning rules, rejected reasons, dim/fact prep, no silent drops |
| `test_extract.py` | 2 | File reading, metadata extraction |
| `test_load.py` | 6* | Schema creation, upserts, FK constraints, idempotency, validation |
| `test_analytics.py` | 7* | Query validation, MoM growth, top products, cohorts, CLV |

*Integration tests require PostgreSQL connection

---

## 🎯 **Why This Project Gets Internship Interviews**

1. **End-to-end demonstration** — employers can see the complete data engineering process
2. **Real business problems** — missing data, cancellations, quality issues that occur in real projects
3. **Technical breadth** — Python, SQL, database design, dashboarding, testing all in one project
4. **Interview-ready explanations** — every component can be discussed in depth during technical interviews
5. **Portfolio quality** — professional README, architecture diagram, test suite, documented decisions
6. **Proven reliability** — pipeline runs end-to-end, tests pass, data validates correctly

---

## 🚀 **Getting Started**

Start by cloning the repository, setting up the environment, and running the pipeline. The project is designed to be run from pause to resume, making it perfect for demonstrating skills in internship interviews and portfolio reviews.

**Key links:**
- `ARCHITECTURE_DIAGRAM.md` — Visual pipeline flowchart (renders correctly on GitHub)
- `sql/analytics.sql` — 20 analytical queries with CTEs and window functions
- `app/streamlit_app.py` — Interactive dashboard source code
- `tests/` — 14+ unit tests ensuring reliability

---

## 📜 License

MIT License — Free to use for learning, portfolio, and interview purposes.

---

## 👨‍💻 Author

Built as a comprehensive portfolio project for Data Analyst internship applications. All components are designed to be explainable in technical interviews and demonstrate practical data engineering skills.

---

*Built with Python, PostgreSQL, Streamlit, and a passion for data engineering.*