CREATE DATABASE IF NOT EXISTS shop_inventory;
CREATE USER IF NOT EXISTS 'shop_user'@'localhost' IDENTIFIED BY 'ShopPass123!';
GRANT ALL PRIVILEGES ON shop_inventory.* TO 'shop_user'@'localhost';
FLUSH PRIVILEGES;

USE shop_inventory;

CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    sku VARCHAR(60) UNIQUE,
    unit VARCHAR(20) NOT NULL DEFAULT 'pcs',
    quantity DECIMAL(12,2) NOT NULL DEFAULT 0,
    low_stock_level DECIMAL(12,2) NOT NULL DEFAULT 5,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transactions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    transaction_type ENUM('PURCHASE','SALE') NOT NULL,
    quantity DECIMAL(12,2) NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    total_amount DECIMAL(14,2) NOT NULL,
    party_name VARCHAR(120),
    transaction_date DATE NOT NULL,
    notes VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_transaction_product FOREIGN KEY(product_id) REFERENCES products(id)
);
