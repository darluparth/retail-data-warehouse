-- Retail Data Warehouse Schema
-- ============================================
-- GRAIN: One row per line item in a sales invoice (valid sales only)
--        Each row represents one product sold in one transaction.
--        Cancellations (InvoiceNo starting with 'C') are excluded.
--        Only rows with valid CustomerID, positive Quantity, positive UnitPrice are included.
--        Revenue = Quantity * UnitPrice (calculated on valid sales rows only)

-- Drop tables if they exist (in reverse dependency order)
DROP TABLE IF EXISTS FactRFM CASCADE;
DROP TABLE IF EXISTS DimRFMSegment CASCADE;
DROP TABLE IF EXISTS FactSales CASCADE;
DROP TABLE IF EXISTS DimDate CASCADE;
DROP TABLE IF EXISTS DimProduct CASCADE;
DROP TABLE IF EXISTS DimCustomer CASCADE;
DROP TABLE IF EXISTS DimCountry CASCADE;

-- ============================================
-- DIMENSION TABLES
-- ============================================

-- DimDate: One row per date
CREATE TABLE DimDate (
    date_id         INTEGER PRIMARY KEY,        -- YYYYMMDD format
    full_date       DATE NOT NULL UNIQUE,
    year            SMALLINT NOT NULL,
    quarter         SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month           SMALLINT NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name      VARCHAR(20) NOT NULL,
    day             SMALLINT NOT NULL CHECK (day BETWEEN 1 AND 31),
    week_of_year    SMALLINT NOT NULL CHECK (week_of_year BETWEEN 1 AND 53),
    day_of_week     SMALLINT NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),  -- 0=Monday
    is_weekend      BOOLEAN NOT NULL
);

CREATE INDEX idx_dimdate_full_date ON DimDate(full_date);
CREATE INDEX idx_dimdate_year_month ON DimDate(year, month);

-- DimProduct: One row per unique product (StockCode + Description)
CREATE TABLE DimProduct (
    product_id      SERIAL PRIMARY KEY,
    stock_code      VARCHAR(50) NOT NULL,
    description     VARCHAR(255) NOT NULL,
    UNIQUE (stock_code, description)
);

CREATE INDEX idx_dimproduct_stock_code ON DimProduct(stock_code);

-- DimCountry: One row per country (must be before DimCustomer due to FK)
CREATE TABLE DimCountry (
    country_id      SERIAL PRIMARY KEY,
    country_name    VARCHAR(100) NOT NULL UNIQUE
);

-- DimCustomer: One row per unique customer
CREATE TABLE DimCustomer (
    customer_id     SERIAL PRIMARY KEY,
    customer_key    INTEGER NOT NULL UNIQUE,    -- Original CustomerID from source
    country_id      INTEGER NOT NULL REFERENCES DimCountry(country_id)
);

CREATE INDEX idx_dimcustomer_customer_key ON DimCustomer(customer_key);
CREATE INDEX idx_dimcustomer_country_id ON DimCustomer(country_id);

-- DimRFMSegment: Lookup table for RFM segment labels
CREATE TABLE DimRFMSegment (
    segment_id      SERIAL PRIMARY KEY,
    segment_name    VARCHAR(50) NOT NULL UNIQUE,
    segment_description TEXT
);

-- ============================================
-- FACT TABLES
-- ============================================

-- FactSales: One row per sales line item (valid sales only)
-- Grain: One row per invoice line item (invoice_no + line_number)
CREATE TABLE FactSales (
    sales_id        BIGSERIAL PRIMARY KEY,
    date_id         INTEGER NOT NULL REFERENCES DimDate(date_id),
    product_id      INTEGER NOT NULL REFERENCES DimProduct(product_id),
    customer_id     INTEGER NOT NULL REFERENCES DimCustomer(customer_id),
    country_id      INTEGER NOT NULL REFERENCES DimCountry(country_id),
    invoice_no      VARCHAR(50) NOT NULL,
    line_number     INTEGER NOT NULL,           -- Line number within invoice
    quantity        INTEGER NOT NULL CHECK (quantity > 0),
    unit_price      NUMERIC(10, 2) NOT NULL CHECK (unit_price > 0),
    revenue         NUMERIC(12, 2) NOT NULL,    -- quantity * unit_price
    UNIQUE (invoice_no, line_number)            -- Business key for deduplication
);

-- Indexes on foreign keys for query performance
CREATE INDEX idx_factsales_date_id ON FactSales(date_id);
CREATE INDEX idx_factsales_product_id ON FactSales(product_id);
CREATE INDEX idx_factsales_customer_id ON FactSales(customer_id);
CREATE INDEX idx_factsales_country_id ON FactSales(country_id);
CREATE INDEX idx_factsales_invoice_no ON FactSales(invoice_no);

-- Composite indexes for common query patterns
CREATE INDEX idx_factsales_date_product ON FactSales(date_id, product_id);
CREATE INDEX idx_factsales_date_customer ON FactSales(date_id, customer_id);
CREATE INDEX idx_factsales_date_country ON FactSales(date_id, country_id);

-- ============================================
-- RFM TABLES
-- ============================================

-- FactRFM: Customer RFM scores and segments
-- Grain: One row per customer
CREATE TABLE FactRFM (
    rfm_id          BIGSERIAL PRIMARY KEY,
    customer_id     INTEGER NOT NULL REFERENCES DimCustomer(customer_id),
    recency_days    INTEGER NOT NULL,
    frequency       INTEGER NOT NULL,
    monetary        NUMERIC(12, 2) NOT NULL,
    recency_score   SMALLINT NOT NULL CHECK (recency_score BETWEEN 1 AND 5),
    frequency_score SMALLINT NOT NULL CHECK (frequency_score BETWEEN 1 AND 5),
    monetary_score  SMALLINT NOT NULL CHECK (monetary_score BETWEEN 1 AND 5),
    rfm_score       VARCHAR(3) NOT NULL,        -- e.g., '555', '432'
    segment_id      INTEGER NOT NULL REFERENCES DimRFMSegment(segment_id),
    calculated_at   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (customer_id)
);

CREATE INDEX idx_factrfm_customer_id ON FactRFM(customer_id);
CREATE INDEX idx_factrfm_segment_id ON FactRFM(segment_id);
CREATE INDEX idx_factrfm_rfm_score ON FactRFM(rfm_score);