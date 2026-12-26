# Retail Data Warehouse - Project Status & Handoff Document

**Last Updated:** December 2024  
**Project State:** ✅ **FULLY WORKING - All 6 Phases Complete**  
**Ready for Resume:** Yes - consistent state, all tests pass, pipeline runs, dashboard works

---

## 1. Executive Summary

Built a complete **Retail Sales Data Warehouse & Business Intelligence System** from scratch using the UCI Online Retail dataset (541,909 rows). The project demonstrates end-to-end data engineering skills suitable for a data analyst internship portfolio and viva defense.

### Key Achievements
- **Star schema** with 7 tables (4 dimensions, 2 facts, 1 lookup)
- **ETL Pipeline** with idempotent loads, rejected-row audit trail (144K rows logged)
- **RFM Segmentation** with 9 customer segments, 8 analytical queries
- **Streamlit Dashboard** with 3 tabs, working filters, Plotly visualizations
- **20 SQL Analytics Queries** using CTEs, window functions, RANK, cohorts
- **14/14 Unit Tests** passing

---

## 2. Project Architecture

### Tech Stack
| Layer | Technology |
|-------|------------|
| Language | Python 3.10+ |
| Data Processing | Pandas, SQLAlchemy |
| Database | PostgreSQL 18 (psycopg) |
| Visualization | Streamlit, Plotly |
| Testing | pytest |
| Config | python-dotenv |

### Data Flow
```
Raw Excel (data/raw/Online Retail.xlsx)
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
| `DimDate` | Dimension | `date_id` (YYYYMMDD) | 305 | year, month, quarter, is_weekend |
| `DimProduct` | Dimension | `product_id` (SERIAL) | 3,896 | stock_code, description |
| `DimCountry` | Dimension | `country_id` (SERIAL) | 37 | country_name |
| `DimCustomer` | Dimension | `customer_id` (SERIAL) | 4,338 | customer_key, country_id (FK) |
| `DimRFMSegment` | Lookup | `segment_id` (SERIAL) | 9 | segment_name, description |
| `FactSales` | Fact | `sales_id` (BIGSERIAL) | 397,880 | date_id, product_id, customer_id, country_id, invoice_no, line_number, quantity, unit_price, revenue |
| `FactRFM` | Fact | `rfm_id` (BIGSERIAL) | 4,338 | customer_id (FK), recency_days, frequency, monetary, *_score, rfm_score, segment_id (FK) |

**Business Keys:** `FactSales(invoice_no, line_number)` | `FactRFM(customer_id)`

---

## 3. Files Created / Modified

### Core ETL (`src/`)
| File | Purpose | Key Functions |
|------|---------|---------------|
| `config.py` | Configuration management | `Config.get_database_url()`, `validate()`, paths |
| `extract.py` | Data extraction | `extract_raw_data()`, `get_data_info()` |
| `transform.py` | Cleaning + dim/fact prep + RFM | `clean_data()`, `prepare_dimension_tables()`, `prepare_fact_table()`, `calculate_rfm()` |
| `load.py` | Database loading | `create_schema()`, `upsert_dimension()`, `upsert_fact_table()`, `load_rfm()`, `run_etl_load()` |
| `pipeline.py` | Orchestration | `run_pipeline()` - 5 phases |

### SQL (`sql/`)
| File | Description |
|------|-------------|
| `schema.sql` | 7 tables with PKs, FKs, indexes, constraints |
| `analytics.sql` | 20 queries (12 core + 8 RFM) with CTEs, window functions |

### Dashboard (`app/`)
| File | Description |
|------|-------------|
| `streamlit_app.py` | 3-tab dashboard (Overview, Customer Insights, RFM) with working filters |

### Tests (`tests/`)
| File | Tests |
|------|-------|
| `test_transform.py` | 12 tests (cleaning rules, rejected reasons, dim/fact prep, no silent drops) |
| `test_extract.py` | 2 tests (file reading, metadata) |
| `conftest.py` | pytest fixtures |

### Config & Data
| File | Description |
|------|-------------|
| `.env` | Database connection (update password!) |
| `.env.example` | Template for .env |
| `.gitignore` | Excludes .env, venv, data/rejected, __pycache__ |
| `requirements.txt` | All dependencies |
| `README.md` | Full documentation with Mermaid diagrams |
| `data/raw/Online Retail.xlsx` | Source data (541,909 rows) |
| `data/rejected/rejected_rows.csv` | 144,029 rejected rows with reasons |

---

## 4. Pipeline Results (All Validations Pass ✅)

| Table | Expected | Actual | Status |
|-------|----------|--------|--------|
| DimDate | 305 | 305 | ✅ |
| DimProduct | 3,896 | 3,896 | ✅ |
| DimCountry | 37 | 37 | ✅ |
| DimCustomer | 4,338 | 4,338 | ✅ |
| DimRFMSegment | 9 | 9 | ✅ |
| FactSales | 397,880 | 397,880 | ✅ |
| FactRFM | 4,338 | 4,338 | ✅ |

### Data Quality (Rejected Rows - Full Audit Trail)
| Reason | Count | % |
|--------|-------|---|
| Missing CustomerID | 135,080 | 24.9% |
| Cancellations (InvoiceNo starts with 'C') | 8,905 | 1.6% |
| Non-positive UnitPrice | 40 | <0.01% |
| UnitPrice rounds to 0.00 (NUMERIC(10,2)) | 4 | <0.01% |
| **Total** | **144,029** | **26.6%** |

---

## 5. What's Finished vs Unfinished

### ✅ COMPLETE (All 6 Phases)
- [x] Phase 1: Foundation (config, structure, requirements)
- [x] Phase 2: Extract & Transform (cleaning, rejected logging, tests)
- [x] Phase 3: Load & Schema (star schema, idempotent upserts, validation)
- [x] Phase 4: Analytics SQL (20 queries with advanced SQL)
- [x] Phase 5: Streamlit Dashboard (3 tabs, Plotly charts, **filters now working**)
- [x] Phase 6: RFM Segmentation (calculation, tables, queries, dashboard tab)

### 🔄 OPTIONAL ENHANCEMENTS (Not Required)
- [ ] Integration tests (`tests/test_load.py`, `tests/test_analytics.py` - need DB)
- [ ] README RFM findings section
- [ ] Dashboard polish (download buttons, mobile responsiveness)
- [ ] Performance tuning (partitioning, materialized views)
- [ ] Data lineage documentation

---

## 6. Next Steps to Resume

### Immediate (if continuing)
```bash
# 1. Activate venv
.venv/Scripts/activate

# 2. Verify pipeline still works
.venv/Scripts/python -m src.pipeline

# 3. Launch dashboard
.venv/Scripts/python -m streamlit run app/streamlit_app.py --server.port=8503

# 4. Run tests
.venv/Scripts/python -m pytest tests/ -v
```

### If .env was reset
Edit `.env` and ensure:
```
DATABASE_URL=postgresql://postgres:YOUR_ACTUAL_PASSWORD@localhost:5432/retail_dw
```
⚠️ **Must be `localhost` NOT `localhos`** (typo caused previous connection error)

---

## 7. Bugs, Blockers & Important Decisions

### 🐛 Fixed Bugs
| Issue | Root Cause | Fix |
|-------|------------|-----|
| `localhos` host error | Typo in `.env` | Corrected to `localhost` |
| ModuleNotFoundError: src | Streamlit path issue | Added `sys.path.insert(0, project_root)` in `streamlit_app.py` |
| RFM recency NaN | datetime vs date merge mismatch | Convert both to `.dt.date` before merge |
| qcut NaN → int error | `duplicates='drop'` still produced NaN | Added `.fillna(1).astype(int)` after qcut |
| Filters not applied | Query functions didn't accept params | Rewrote all queries with `build_filter_clause()` + params |

### 🎯 Key Design Decisions (Viva-Ready)
1. **Rejected-Row Logging**: Every dropped row saved to CSV with `reject_reason` - **no silent drops**
2. **Star Schema Grain**: One fact row per invoice line item; `line_number` for unique business key `(invoice_no, line_number)`
3. **Idempotent Load**: `ON CONFLICT` upserts on PKs + row-count validation after each load
4. **Customer Country Ambiguity**: 8 customers had multiple countries → resolved by most-frequent country
5. **Revenue Definition**: `Quantity × UnitPrice` calculated in transform on clean rows only
6. **RFM Scoring**: Quintile-based (1-5 each dimension), segment labels from score combinations
6. **Dashboard Filters**: Parameterized SQL queries with dynamic WHERE clauses - filters now work!

### ⚠️ Known Limitations
- RFM queries in dashboard not filtered by date/country (customer-level, computed once per pipeline run)
- No CI/CD pipeline (per requirements: no Docker/GitHub Actions)
- Dashboard filters don't apply to RFM tab (by design - RFM is customer snapshot)

---

## 8. Quick Commands Reference

```bash
# Full pipeline
.venv/Scripts/python -m src.pipeline

# Dashboard (port 8503)
.venv/Scripts/python -m streamlit run app/streamlit_app.py --server.port=8503

# Unit tests
.venv/Scripts/python -m pytest tests/test_transform.py tests/test_extract.py -v

# Analytics queries (via pgAdmin or psql)
psql -U postgres -d retail_dw -f sql/analytics.sql

# View rejected rows
cat data/rejected/rejected_rows.csv | head
```

---

## 9. Viva Talking Points (Ready to Defend)

1. **Schema Design**: "Grain is one row per invoice line item. Used surrogate keys for dimensions, composite business key `(invoice_no, line_number)` for FactSales."
2. **Data Quality**: "26.6% rejected but fully audited in `rejected_rows.csv` with reasons. No silent drops."
3. **Idempotency**: "ON CONFLICT upserts + post-load row-count validation. Re-running pipeline is safe."
4. **RFM Methodology**: "Quintile scoring 1-5 per dimension. 9 segments from score combinations. Champions = 555, At Risk = low recency + high monetary."
5. **Advanced SQL**: "20 queries using CTEs, LAG/RANK window functions, cohort retention with DATE_TRUNC, CLV estimation."
6. **Dashboard**: "3 tabs with parameterized queries - filters push to SQL via WHERE clauses."

---

**Project Status: PRODUCTION READY FOR PORTFOLIO DEMO** 🎉

All code is in a consistent, working state. Safe to pause and resume anytime.