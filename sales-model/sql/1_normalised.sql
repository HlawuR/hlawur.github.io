-- The normalised database (third normal form).
-- Each fact is stored once, and keys and checks keep bad data out.
CREATE SCHEMA normalised;

CREATE TABLE normalised.province (
    province_id   INTEGER PRIMARY KEY,
    province_name VARCHAR NOT NULL UNIQUE
);
CREATE TABLE normalised.city (
    city_id     INTEGER PRIMARY KEY,
    city_name   VARCHAR NOT NULL,
    province_id INTEGER NOT NULL REFERENCES normalised.province (province_id)
);
CREATE TABLE normalised.customer (
    customer_id   INTEGER PRIMARY KEY,
    customer_name VARCHAR NOT NULL,
    segment       VARCHAR NOT NULL,
    city_id       INTEGER NOT NULL REFERENCES normalised.city (city_id)
);
CREATE TABLE normalised.sales_rep (
    rep_id   INTEGER PRIMARY KEY,
    rep_name VARCHAR NOT NULL
);
CREATE TABLE normalised.category (
    category_id   INTEGER PRIMARY KEY,
    category_name VARCHAR NOT NULL UNIQUE
);
CREATE TABLE normalised.supplier (
    supplier_id   INTEGER PRIMARY KEY,
    supplier_name VARCHAR NOT NULL
);
CREATE TABLE normalised.product (
    product_id   INTEGER PRIMARY KEY,
    product_name VARCHAR NOT NULL,
    category_id  INTEGER NOT NULL REFERENCES normalised.category (category_id),
    supplier_id  INTEGER NOT NULL REFERENCES normalised.supplier (supplier_id)
);
CREATE TABLE normalised.customer_order (
    order_id    INTEGER PRIMARY KEY,
    order_date  DATE NOT NULL,
    customer_id INTEGER NOT NULL REFERENCES normalised.customer (customer_id),
    rep_id      INTEGER NOT NULL REFERENCES normalised.sales_rep (rep_id)
);
-- The price and cost are kept on the line, because they change over time.
CREATE TABLE normalised.order_line (
    order_id   INTEGER NOT NULL REFERENCES normalised.customer_order (order_id),
    line_no    INTEGER NOT NULL,
    product_id INTEGER NOT NULL REFERENCES normalised.product (product_id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(10, 2) NOT NULL CHECK (unit_price > 0),
    unit_cost  DECIMAL(10, 2) NOT NULL CHECK (unit_cost > 0),
    PRIMARY KEY (order_id, line_no)
);
