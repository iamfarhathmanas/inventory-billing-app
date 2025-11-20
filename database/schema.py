"""
Database schema initialization
Creates all necessary tables for the Inventory & Billing Management System
"""
from database.db_config import get_db, get_db_type


def _get_auto_increment():
    """Get auto increment syntax based on database type"""
    if get_db_type() == 'mysql':
        return 'AUTO_INCREMENT'
    return 'AUTOINCREMENT'


def create_tables():
    """Create all database tables"""
    db = get_db()
    cursor = db.cursor()
    auto_inc = _get_auto_increment()
    
    # Users table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY {auto_inc},
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'staff',
            full_name VARCHAR(100),
            email VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    """)
    
    # Activity logs table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY {auto_inc},
            user_id INTEGER,
            action VARCHAR(100) NOT NULL,
            table_name VARCHAR(50),
            record_id INTEGER,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    # Categories table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY {auto_inc},
            name VARCHAR(100) UNIQUE NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Products table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY {auto_inc},
            name VARCHAR(200) NOT NULL,
            barcode VARCHAR(100) UNIQUE,
            category_id INTEGER,
            description TEXT,
            quantity INTEGER DEFAULT 0,
            min_stock_level INTEGER DEFAULT 10,
            unit_price DECIMAL(10, 2) NOT NULL,
            gst_percentage DECIMAL(5, 2) DEFAULT 0,
            batch_number VARCHAR(50),
            expiry_date DATE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    """)
    
    # Customers table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY {auto_inc},
            name VARCHAR(100) NOT NULL,
            phone VARCHAR(20),
            email VARCHAR(100),
            address TEXT,
            gstin VARCHAR(15),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Sales table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY {auto_inc},
            invoice_number VARCHAR(50) UNIQUE NOT NULL,
            customer_id INTEGER,
            user_id INTEGER,
            total_amount DECIMAL(10, 2) NOT NULL,
            discount_amount DECIMAL(10, 2) DEFAULT 0,
            gst_amount DECIMAL(10, 2) DEFAULT 0,
            final_amount DECIMAL(10, 2) NOT NULL,
            payment_mode VARCHAR(20) NOT NULL,
            status VARCHAR(20) DEFAULT 'completed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    # Sale items table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY {auto_inc},
            sale_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10, 2) NOT NULL,
            gst_percentage DECIMAL(5, 2) DEFAULT 0,
            discount_percentage DECIMAL(5, 2) DEFAULT 0,
            subtotal DECIMAL(10, 2) NOT NULL,
            FOREIGN KEY (sale_id) REFERENCES sales(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)
    
    # Purchases table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY {auto_inc},
            supplier_name VARCHAR(100),
            invoice_number VARCHAR(50),
            total_amount DECIMAL(10, 2) NOT NULL,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    # Purchase items table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS purchase_items (
            id INTEGER PRIMARY KEY {auto_inc},
            purchase_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price DECIMAL(10, 2) NOT NULL,
            batch_number VARCHAR(50),
            expiry_date DATE,
            FOREIGN KEY (purchase_id) REFERENCES purchases(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)
    
    # Expenses table
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY {auto_inc},
            category VARCHAR(100) NOT NULL,
            amount DECIMAL(10, 2) NOT NULL,
            description TEXT,
            user_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    # Create indexes for better performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_barcode ON products(barcode)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_invoice ON sales(invoice_number)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(created_at)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_activity_logs_user ON activity_logs(user_id)")
    
    db.commit()
    print("Database tables created successfully!")


def init_default_data():
    """Initialize default admin user"""
    from utils.db_helpers import get_row_value
    
    db = get_db()
    cursor = db.cursor()
    
    # Check if admin exists
    cursor.execute("SELECT COUNT(*) as count FROM users WHERE username = 'admin'")
    result = cursor.fetchone()
    
    # Handle both sqlite3.Row, tuple (SQLite) and dict (MySQL) results
    if result is None:
        count = 0
    else:
        # Try to get by column name first, then by index
        count = get_row_value(result, 'count')
        if count is None:
            count = get_row_value(result, 0) or 0
    
    if count == 0:
        # Create default admin user (password: admin123)
        import hashlib
        password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
        cursor.execute("""
            INSERT INTO users (username, password, role, full_name, email)
            VALUES (?, ?, ?, ?, ?)
        """, ('admin', password_hash, 'admin', 'Administrator', 'admin@system.com'))
        
        # Create default category
        cursor.execute("""
            INSERT INTO categories (name, description)
            VALUES (?, ?)
        """, ('General', 'General category for products'))
        
        db.commit()
        print("Default admin user created (username: admin, password: admin123)")
        print("Default category 'General' created")


if __name__ == '__main__':
    from database.db_config import init_database
    init_database()
    create_tables()
    init_default_data()

