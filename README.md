# Inventory & Billing Management System

A comprehensive desktop-based Inventory & Billing Management System built using Python (Tkinter) with SQLite as the backend database.

## Features

### 1. Inventory Management
- Add/edit/delete products
- Product categories management
- Track quantity, price, GST%, batch number, expiry date
- Low-stock automatic alerts
- Import/export inventory via CSV

### 2. Billing / POS System
- Add products by search or barcode scanning
- Auto calculation of GST, discount, total
- Customer details capture
- Multiple payment modes (Cash, UPI, Card)
- Bill hold & resume option (framework ready)

### 3. Invoice Generator
- Auto invoice number generation
- Print invoice
- Save as PDF (ReportLab)
- Past invoice history lookup

### 4. Dashboard Analytics
- Daily/Monthly sales summary
- Total stock value
- Top-selling products
- Sales trend charts
- Expense vs income visualization

### 5. User Authentication
- Login screen
- Admin & Staff roles
- Activity logs (audit trail)

### 6. Database
- SQLite for local use (default)
- Optional MySQL support (configure in `database/db_config.py`)
- Clean schema using OOP models

## Tech Stack

- **Python 3**
- **Tkinter** (GUI)
- **SQLite** / MySQL
- **ReportLab** (PDF bills)
- **Pillow** (Images)
- **Matplotlib** (Charts)
- **PyZbar** (Barcode scanning)

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python main.py
```

## Default Login Credentials

- **Username:** admin
- **Password:** admin123

**Note:** Change the default password after first login for security.

## Project Structure

```
I&B Management System/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── database/
│   ├── db_config.py       # Database configuration
│   └── schema.py          # Database schema
├── models/
│   ├── user.py            # User model
│   ├── product.py         # Product model
│   ├── category.py        # Category model
│   ├── sale.py            # Sale/Invoice model
│   └── customer.py         # Customer model
├── views/
│   ├── login_window.py    # Login interface
│   ├── main_window.py     # Main application window
│   ├── inventory_view.py  # Inventory management
│   ├── billing_view.py    # Billing/POS system
│   └── dashboard_view.py  # Dashboard analytics
└── utils/
    ├── logger.py          # Activity logging
    ├── pdf_generator.py   # PDF invoice generation
    └── barcode_scanner.py # Barcode scanning
```

## Usage

### Inventory Management
1. Navigate to **Inventory** from the main menu
2. Click **Add Product** to add new products
3. Use **Search** to find products quickly
4. Click **Import CSV** to bulk import products
5. Click **Low Stock Alert** to view products below minimum stock level

### Billing
1. Navigate to **Billing** from the main menu
2. Search for products or scan barcode
3. Add products to cart
4. Enter customer details (optional)
5. Select payment mode
6. Click **Generate Invoice** to complete the sale

### Dashboard
1. View sales summary and statistics
2. Check top-selling products
3. Monitor stock value
4. View sales trends and charts

### Invoice Management
1. Go to **Tools > Invoice History**
2. Search for invoices by invoice number
3. Click **Generate PDF** to create PDF invoice

## CSV Import Format

When importing products via CSV, use the following columns:
- name
- barcode
- category
- quantity
- min_stock_level
- unit_price
- gst_percentage
- description
- batch_number
- expiry_date

## Database Configuration

### SQLite (Default)
No configuration needed. The database file `inventory_billing.db` will be created automatically.

### MySQL
Edit `database/db_config.py` and modify the `init_database()` call:
```python
init_database('mysql', host='localhost', user='root', password='your_password', database='inventory_billing')
```

## Barcode Scanning

The system supports barcode scanning via webcam. Click **Scan Barcode** in the billing view to scan product barcodes.

**Note:** Ensure your webcam is connected and permissions are granted.

## PDF Invoices

Invoices are automatically saved in the `invoices/` directory with the filename format: `INV-YYYYMMDD-XXXX.pdf`

## License

This project is open source and available for educational and commercial use.

## Support

For issues or questions, please check the code comments or refer to the documentation in each module.

