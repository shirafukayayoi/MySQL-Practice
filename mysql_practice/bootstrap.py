from __future__ import annotations

from textwrap import dedent


def build_schema_sql(database: str) -> list[str]:
    return [
        f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci",
        f"USE `{database}`",
        "SET FOREIGN_KEY_CHECKS = 0",
        "DROP TABLE IF EXISTS order_items",
        "DROP TABLE IF EXISTS orders",
        "DROP TABLE IF EXISTS products",
        "DROP TABLE IF EXISTS customers",
        "DROP TABLE IF EXISTS employees",
        "DROP TABLE IF EXISTS departments",
        "SET FOREIGN_KEY_CHECKS = 1",
        dedent(
            """
            CREATE TABLE departments (
              department_id INT PRIMARY KEY,
              department_name VARCHAR(50) NOT NULL
            )
            """
        ).strip(),
        dedent(
            """
            CREATE TABLE employees (
              employee_id INT PRIMARY KEY,
              employee_name VARCHAR(50) NOT NULL,
              department_id INT NOT NULL,
              salary INT NOT NULL,
              hire_date DATE NOT NULL,
              FOREIGN KEY (department_id) REFERENCES departments(department_id)
            )
            """
        ).strip(),
        dedent(
            """
            CREATE TABLE customers (
              customer_id INT PRIMARY KEY,
              customer_name VARCHAR(80) NOT NULL,
              city VARCHAR(50) NOT NULL,
              customer_type VARCHAR(30) NOT NULL
            )
            """
        ).strip(),
        dedent(
            """
            CREATE TABLE products (
              product_id INT PRIMARY KEY,
              product_name VARCHAR(80) NOT NULL,
              category VARCHAR(50) NOT NULL,
              price INT NOT NULL
            )
            """
        ).strip(),
        dedent(
            """
            CREATE TABLE orders (
              order_id INT PRIMARY KEY,
              customer_id INT NOT NULL,
              order_date DATE NOT NULL,
              status VARCHAR(20) NOT NULL,
              FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
            """
        ).strip(),
        dedent(
            """
            CREATE TABLE order_items (
              order_item_id INT PRIMARY KEY,
              order_id INT NOT NULL,
              product_id INT NOT NULL,
              quantity INT NOT NULL,
              FOREIGN KEY (order_id) REFERENCES orders(order_id),
              FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
            """
        ).strip(),
    ]


def build_seed_sql(database: str) -> list[str]:
    return [
        f"USE `{database}`",
        "INSERT INTO departments (department_id, department_name) VALUES (1, 'Sales'), (2, 'Engineering'), (3, 'Support'), (4, 'HR')",
        "INSERT INTO employees (employee_id, employee_name, department_id, salary, hire_date) VALUES "
        "(1, 'Tanaka', 1, 420000, '2021-04-01'),"
        "(2, 'Sato', 2, 650000, '2019-07-15'),"
        "(3, 'Suzuki', 2, 720000, '2018-11-01'),"
        "(4, 'Kobayashi', 3, 390000, '2022-02-10'),"
        "(5, 'Ito', 1, 510000, '2020-06-20'),"
        "(6, 'Yamada', 4, 460000, '2023-01-05'),"
        "(7, 'Nakamura', 3, 430000, '2021-09-12')",
        "INSERT INTO customers (customer_id, customer_name, city, customer_type) VALUES "
        "(1, 'Alpha Corp', 'Tokyo', 'enterprise'),"
        "(2, 'Beta Shop', 'Osaka', 'smb'),"
        "(3, 'Gamma Foods', 'Nagoya', 'enterprise'),"
        "(4, 'Delta Works', 'Fukuoka', 'startup')",
        "INSERT INTO products (product_id, product_name, category, price) VALUES "
        "(1, 'Laptop', 'Electronics', 120000),"
        "(2, 'Mouse', 'Electronics', 3000),"
        "(3, 'Desk', 'Furniture', 45000),"
        "(4, 'Chair', 'Furniture', 18000),"
        "(5, 'Monitor', 'Electronics', 38000)",
        "INSERT INTO orders (order_id, customer_id, order_date, status) VALUES "
        "(1, 1, '2024-01-10', 'shipped'),"
        "(2, 2, '2024-01-11', 'pending'),"
        "(3, 1, '2024-02-01', 'shipped'),"
        "(4, 3, '2024-02-14', 'shipped'),"
        "(5, 4, '2024-03-02', 'canceled'),"
        "(6, 2, '2024-03-10', 'shipped'),"
        "(7, 3, '2024-03-18', 'pending')",
        "INSERT INTO order_items (order_item_id, order_id, product_id, quantity) VALUES "
        "(1, 1, 1, 2),"
        "(2, 1, 2, 5),"
        "(3, 2, 4, 2),"
        "(4, 3, 3, 1),"
        "(5, 3, 4, 4),"
        "(6, 4, 5, 2),"
        "(7, 4, 2, 10),"
        "(8, 5, 1, 1),"
        "(9, 6, 3, 1),"
        "(10, 6, 5, 1),"
        "(11, 7, 2, 20)",
    ]
