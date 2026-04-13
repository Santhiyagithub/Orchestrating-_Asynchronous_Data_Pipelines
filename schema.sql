-- PostgreSQL Schema for Orchestrating Asynchronous Data Pipelines

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    product VARCHAR(255) NOT NULL,
    price INTEGER NOT NULL,
    timestamp TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    dedup_hash VARCHAR(64) UNIQUE, -- deduplication unique constraint
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index for faster querying
CREATE INDEX IF NOT EXISTS idx_products_timestamp ON products(timestamp);
CREATE INDEX IF NOT EXISTS idx_products_dedup_hash ON products(dedup_hash);

-- Summary view for category/product analytics
CREATE OR REPLACE VIEW product_summary AS
SELECT 
    product,
    COUNT(*) as total_entries,
    MIN(price) as min_price,
    MAX(price) as max_price,
    AVG(price) as avg_price,
    MAX(timestamp) as last_updated
FROM products
GROUP BY product;
