SHOP INVENTORY MANAGEMENT - FLASK + MYSQL

FEATURES
1. Add products with SKU, unit, opening stock and low-stock threshold.
2. Record purchases (stock increases).
3. Record sales (stock decreases; sale is blocked if stock is insufficient).
4. Dashboard shows product count, purchase total, sales total, current stock and recent entries.
5. Transaction history shows all purchase/sale records.

REQUIREMENTS
- Python 3.10 or newer
- MySQL Server 8.x running locally or reachable over the network
- Windows PowerShell (commands below are for Windows)

STEP 1 - CREATE PROJECT FOLDER
Extract this ZIP. Open PowerShell in the extracted shop_inventory_app folder.

STEP 2 - CREATE PYTHON VIRTUAL ENVIRONMENT
py -m venv venv
.\venv\Scripts\Activate.ps1

If activation is blocked, run this once in the same PowerShell window:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
Then activate again.

STEP 3 - INSTALL PYTHON PACKAGES
python -m pip install --upgrade pip
pip install -r requirements.txt

STEP 4 - CREATE MYSQL DATABASE AND TABLES
Open MySQL Workbench OR log in from PowerShell:
mysql -u root -p

At the mysql> prompt, run:
SOURCE C:/full/path/to/shop_inventory_app/schema.sql;

Replace the path with the actual extracted path. Forward slashes are easiest.
If the mysql command is not recognized, use MySQL Workbench:
- Open Workbench and connect to your local MySQL server.
- Open schema.sql in a query tab.
- Click the lightning bolt Execute button.
- Confirm shop_inventory, products and transactions exist under Schemas.

IMPORTANT:
schema.sql creates a practice user shop_user with password ShopPass123! for localhost.
For a real deployment, change this password and use a strong secret. Do not expose MySQL port 3306 publicly.

STEP 5 - CONFIGURE DATABASE SETTINGS
The default settings in app.py match schema.sql for a local MySQL server.
If MySQL is on another server, set DB_HOST to that server's private IP.
You can set environment variables in PowerShell before starting:
$env:DB_HOST="127.0.0.1"
$env:DB_PORT="3306"
$env:DB_NAME="shop_inventory"
$env:DB_USER="shop_user"
$env:DB_PASSWORD="ShopPass123!"

STEP 6 - START THE APPLICATION
In the project folder, with venv active:
python app.py

Expected message:
Running on http://127.0.0.1:5000

Open Chrome and visit:
http://127.0.0.1:5000

STEP 7 - TEST THE PROJECT
A. Click Products.
   Add product: Rice, SKU RICE001, unit kg, opening stock 100, low-stock level 10.
   Add another: Sugar, SKU SUGAR001, unit kg, opening stock 50, low-stock level 5.
B. Click New Entry.
   Record a PURCHASE: Rice, quantity 20, unit price 45, party Supplier A.
   Save. Rice stock should become 120 kg.
C. Record a SALE: Rice, quantity 15, unit price 60, party Customer A.
   Save. Rice stock should become 105 kg.
D. Open Dashboard. Check current stock and purchase/sales totals.
E. Open Transactions to see the saved records.
F. Try selling 999 kg Rice. It should reject the sale because stock is insufficient.

HOW STOCK IS CALCULATED
Current stock = Opening stock + Total purchased quantity - Total sold quantity.
Purchase/sale entries are stored in the transactions table. Product opening stock is stored in products.quantity.

DATABASE TABLES
products: product master and opening stock.
transactions: every purchase and sale record, with quantity, price, total, date and party.

TROUBLESHOOTING
- Access denied: verify DB_USER, DB_PASSWORD and that schema.sql ran successfully.
- Can't connect: make sure MySQL service is running and DB_HOST/DB_PORT are correct.
- Unknown database: execute schema.sql again.
- Port 5000 busy: PowerShell command: $env:PORT="5001" then python app.py; open http://127.0.0.1:5001.
- mysql not recognized: use MySQL Workbench or add MySQL Server's bin folder to Windows PATH.
- TemplateNotFound: run python app.py from the project root; do not move the templates folder.

STOP APP
Press Ctrl+C in the PowerShell window.

NOTE
This is a learning/demo project. It does not yet include login, tax invoices, supplier/customer master records, backups, audit permissions or production security. Debug mode is for local practice only.
