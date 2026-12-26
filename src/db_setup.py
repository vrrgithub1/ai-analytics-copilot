import duckdb

def get_warehouse_connection(db_path: str = ":memory:") -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(database=db_path)

    con.execute("""
        CREATE OR REPLACE TABLE customers (
            customer_id VARCHAR,
            customer_name VARCHAR,
            region VARCHAR,
            segment VARCHAR
        );
        INSERT INTO customers VALUES
            ('C-01', 'Northstar Health', 'East', 'Enterprise'),
            ('C-02', 'Pacific Retail', 'West', 'Enterprise'),
            ('C-03', 'Summit Logistics', 'West', 'Mid-Market'),
            ('C-04', 'Harbor Financial', 'East', 'Enterprise'),
            ('C-05', 'Lakeside Foods', 'Midwest', 'SMB');

        CREATE OR REPLACE TABLE products (
            product_id VARCHAR,
            product_name VARCHAR,
            category VARCHAR,
            unit_price DOUBLE
        );
        INSERT INTO products VALUES
            ('P-01', 'Analytics Suite Pro', 'Software', 12000.0),
            ('P-02', 'Data Connector Pack', 'Add-on', 4500.0),
            ('P-03', 'AI Advisory Hours', 'Services', 8000.0);

        CREATE OR REPLACE TABLE orders (
            order_id VARCHAR,
            order_date DATE,
            customer_id VARCHAR,
            product_id VARCHAR,
            quantity INT,
            total_amount DOUBLE,
            status VARCHAR
        );
        INSERT INTO orders VALUES
            ('O-101', '2026-10-15', 'C-01', 'P-01', 2, 24000.0, 'Completed'),
            ('O-102', '2026-10-20', 'C-02', 'P-01', 3, 36000.0, 'Completed'),
            ('O-103', '2026-11-05', 'C-03', 'P-02', 4, 18000.0, 'Completed'),
            ('O-104', '2026-11-12', 'C-04', 'P-03', 2, 16000.0, 'Completed'),
            ('O-105', '2026-11-18', 'C-02', 'P-03', 3, 24000.0, 'Completed'),
            ('O-106', '2026-12-02', 'C-01', 'P-02', 3, 13500.0, 'Completed'),
            ('O-107', '2026-12-10', 'C-05', 'P-01', 1, 12000.0, 'Completed'),
            ('O-108', '2026-12-18', 'C-04', 'P-01', 2, 24000.0, 'Completed'),
            ('O-109', '2026-12-20', 'C-03', 'P-03', 1, 8000.0, 'Cancelled');
    """)
    return con

SCHEMA_DESCRIPTION = """
Tables available in DuckDB:
1. customers(customer_id VARCHAR, customer_name VARCHAR, region VARCHAR, segment VARCHAR)
2. products(product_id VARCHAR, product_name VARCHAR, category VARCHAR, unit_price DOUBLE)
3. orders(order_id VARCHAR, order_date DATE, customer_id VARCHAR, product_id VARCHAR, quantity INT, total_amount DOUBLE, status VARCHAR)
   - Note: status values are 'Completed' or 'Cancelled'. Always filter status = 'Completed' for revenue unless asked otherwise.
"""