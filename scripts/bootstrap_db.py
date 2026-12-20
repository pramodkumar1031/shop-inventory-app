import json
import os
import boto3
import mysql.connector

region = os.environ["AWS_REGION"]

master_secret_arn = os.environ["RDS_MASTER_SECRET_ARN"]

app_password = os.environ["APP_DB_PASSWORD"]

db_host = os.environ["DB_HOST"]

# Retrieve RDS-generated master credentials
client = boto3.client(
    "secretsmanager",
    region_name=region
)

response = client.get_secret_value(
    SecretId=master_secret_arn
)

master = json.loads(response["SecretString"])

# Connect to RDS
conn = mysql.connector.connect(
    host=db_host,
    port=3306,
    user=master["username"],
    password=master["password"]
)

cur = conn.cursor()

# Create database
cur.execute(
    "CREATE DATABASE IF NOT EXISTS shop_inventory"
)

# Create application user
cur.execute(
    "CREATE USER IF NOT EXISTS 'shop_user'@'%' IDENTIFIED BY %s",
    (app_password,)
)

# Update application user's password
cur.execute(
    "ALTER USER 'shop_user'@'%' IDENTIFIED BY %s",
    (app_password,)
)

# Grant permissions
cur.execute("""
GRANT ALL PRIVILEGES
ON shop_inventory.*
TO 'shop_user'@'%'
""")

cur.execute("USE shop_inventory")

# Create products table
cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    sku VARCHAR(60) UNIQUE,
    unit VARCHAR(20) DEFAULT 'pcs',
    quantity DECIMAL(12,2) DEFAULT 0,
    low_stock_level DECIMAL(12,2) DEFAULT 5,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Create transactions table
cur.execute("""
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
    FOREIGN KEY (product_id) REFERENCES products(id)
)
""")

conn.commit()

cur.close()
conn.close()

print("Database and tables created successfully.")