# Fix Summary: DatabaseError - column c.country_name does not exist

## Root Cause
The `build_filter_clause()` function in `app/streamlit_app.py` always generated `c.country_name` in the SQL WHERE clause. However, in the `get_customer_segments()` function, the alias `c` refers to `DimCustomer`, not `DimCountry`. The `country_name` column exists in `DimCountry`, which is aliased as `co`.

This caused the error:
```
psycopg.errors.UndefinedColumn: column c.country_name does not exist
LINE 12: WHERE d.full_date BETWEEN $1 AND $2 AND c.country_name...
HINT: Perhaps you meant to reference the column "co.country_name".
```

## Changes Made

### 1. Modified `build_filter_clause()` function
- Added `country_alias='c'` parameter to function signature
- Changed the country filter line from:
  ```python
  conditions.append(f"c.country_name IN ({placeholders})")
  ```
  to:
  ```python
  conditions.append(f"{country_alias}.country_name IN ({placeholders})")
  ```

### 2. Updated the `get_customer_segments()` call site
- Changed: `build_filter_clause(date_range, selected_countries, selected_products)`
- To: `build_filter_clause(date_range, selected_countries, selected_products, country_alias="co")`

## Result
The generated SQL now correctly references `co.country_name` (DimCountry) instead of `c.country_name` (DimCustomer), resolving the UndefinedColumn error.

## Project Status Reference
Per `PROJECT_STATUS.md`:
- ✅ All 6 phases complete
- ✅ 14/14 unit tests passing  
- ✅ Pipeline runs, dashboard works
- 🔄 Optional enhancements remain (not required)
- Project is production-ready for portfolio demo