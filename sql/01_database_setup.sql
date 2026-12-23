CREATE DATABASE IF NOT EXISTS revenueiq;


USE revenueiq;

SELECT DATABASE();

CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR(20) PRIMARY KEY,
    order_date DATE NOT NULL,
    customer_name VARCHAR(100),
    state VARCHAR(50),
    city VARCHAR(50)
);

DESCRIBE orders;
DESCRIBE orders;
CREATE TABLE IF NOT EXISTS order_details (
    detail_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(20) NOT NULL,
    amount DECIMAL(12,2),
    profit DECIMAL(12,2),
    quantity INT,
    category VARCHAR(50),
    sub_category VARCHAR(50),
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);


DESCRIBE order_details;

CREATE TABLE IF NOT EXISTS sales_targets (
    target_month DATE NOT NULL,
    category VARCHAR(50) NOT NULL,
    target DECIMAL(12,2) NOT NULL,
    PRIMARY KEY (target_month, category)
);

DESCRIBE sales_targets;

SHOW TABLES;

SELECT COUNT(*) FROM orders;

SELECT COUNT(*) FROM order_details;

SELECT * FROM revenueiq.orders
WHERE order_id = 'B-25601';

SHOW CREATE TABLE revenueiq.order_details;

START TRANSACTION;

INSERT INTO order_details
(order_id, amount, profit, quantity, category, sub_category)
VALUES
('B-25601', 1275, -1148, 7, 'Furniture', 'Bookcases');

SELECT * FROM order_details;

ROLLBACK;

CREATE TABLE details_staging (
    order_id VARCHAR(20),
    amount DECIMAL(12,2),
    profit DECIMAL(12,2),
    quantity INT,
    category VARCHAR(50),
    sub_category VARCHAR(50)
);

SELECT COUNT(*) FROM details_staging;


SELECT COUNT(*) FROM order_details;

INSERT INTO order_details
(order_id, amount, profit, quantity, category, sub_category)

SELECT order_id, amount, profit, quantity, category, sub_category
FROM details_staging;

SELECT COUNT(*) FROM order_details;

SELECT COUNT(*) FROM sales_targets;