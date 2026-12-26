# Architecture Diagram

Below is the Mermaid diagram illustrating the Retail Data Warehouse project architecture. 

## Diagram

```mermaid
flowchart TB
    %% Nodes
    A[(UCI Online Retail Excel File)] 
    B[extract.py] 
    C[clean_data()] 
    D[Valid Rows] 
    E[Rejected Rows] 
    F[prepare_dimension_tables()] 
    G[prepare_fact_table()] 
    H[DimDate, DimProduct, DimCustomer, DimCountry] 
    I[FactSales] 
    J[(data/rejected/rejected_rows.csv)] 
    K[load.py upsert_dimension()] 
    L[load.py upsert_fact_table()] 
    M[PostgreSQL retail_dw] 
    N[sql/analytics.sql] 
    O[10+ Analytical Queries] 
    P[app/streamlit_app.py] 
    Q[Streamlit + Plotly Interactive Dashboard] 
    R[pytest Transformation Tests] 
    S[pytest Load & Query Tests]
    
    %% Edges
    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    D --> G
    F --> H
    G --> I
    E --> J
    H --> K
    I --> L
    K --> M
    L --> M
    M --> N
    N --> O
    M --> P
    P --> Q
    C --> R
    M --> S
    
    %% Styles
    style A fill:#e1f5fe
    style M fill:#fff3e0
    style J fill:#ffebee
    style Q fill:#e8f5e9
```

## Diagram Explanation

The flowchart illustrates the complete data pipeline:

**Extract**: Reads the UCI Online Retail Excel file
**Transform**: Cleans data, separates valid/rejected rows, prepares dimension and fact tables
**Load**: Upserts data into PostgreSQL database
**Analytics**: Runs 20+ SQL queries with CTEs and window functions
**Dashboard**: Streamlit dashboard with 3 tabs and interactive filters
**Tests**: pytest transformation and load tests

### Key Components:
- **Data Sources**: UCI Online Retail dataset (541,909 rows)
- **ETL Pipeline**: Extract → Transform → Load with rejected-row audit trail
- **Star Schema**: 7 tables (4 dimensions, 2 facts, 1 lookup)
- **Analytics**: 20 queries using CTEs, window functions, cohort analysis
- **Dashboard**: 3 tabs (Overview, Customer Insights, RFM Segmentation)
- **Quality**: 14 transformation tests + load/query tests