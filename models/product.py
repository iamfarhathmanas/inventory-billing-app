"""
Product model
"""
from datetime import datetime
from database.db_config import get_db
from utils.logger import log_activity


class Product:
    """Product model class"""
    
    def __init__(self, id=None, name=None, barcode=None, category_id=None,
                 description=None, quantity=0, min_stock_level=10,
                 unit_price=0.0, gst_percentage=0.0, batch_number=None,
                 expiry_date=None, created_at=None, updated_at=None):
        self.id = id
        self.name = name
        self.barcode = barcode
        self.category_id = category_id
        self.description = description
        self.quantity = quantity
        self.min_stock_level = min_stock_level
        self.unit_price = unit_price
        self.gst_percentage = gst_percentage
        self.batch_number = batch_number
        self.expiry_date = expiry_date
        self.created_at = created_at
        self.updated_at = updated_at
    
    def save(self, user_id: int = None):
        """Save product (insert or update)"""
        db = get_db()
        cursor = db.cursor()
        
        if self.id:
            # Update
            cursor.execute("""
                UPDATE products 
                SET name=?, barcode=?, category_id=?, description=?, 
                    quantity=?, min_stock_level=?, unit_price=?, gst_percentage=?,
                    batch_number=?, expiry_date=?, updated_at=CURRENT_TIMESTAMP
                WHERE id=?
            """, (self.name, self.barcode, self.category_id, self.description,
                  self.quantity, self.min_stock_level, self.unit_price,
                  self.gst_percentage, self.batch_number, self.expiry_date, self.id))
            action = 'update'
        else:
            # Insert
            cursor.execute("""
                INSERT INTO products 
                (name, barcode, category_id, description, quantity, min_stock_level,
                 unit_price, gst_percentage, batch_number, expiry_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (self.name, self.barcode, self.category_id, self.description,
                  self.quantity, self.min_stock_level, self.unit_price,
                  self.gst_percentage, self.batch_number, self.expiry_date))
            self.id = cursor.lastrowid
            action = 'create'
        
        db.commit()
        log_activity(user_id, action, 'products', self.id, 
                    f"Product: {self.name} - Qty: {self.quantity}")
        return self.id
    
    def delete(self, user_id: int = None):
        """Delete product"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM products WHERE id=?", (self.id,))
        db.commit()
        log_activity(user_id, 'delete', 'products', self.id, f"Deleted product: {self.name}")
    
    @staticmethod
    def get_all():
        """Get all products with category name"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            ORDER BY p.name
        """)
        return cursor.fetchall()
    
    @staticmethod
    def get_by_id(product_id: int):
        """Get product by ID"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.id = ?
        """, (product_id,))
        row = cursor.fetchone()
        if row:
            return Product(
                id=row[0], name=row[1], barcode=row[2], category_id=row[3],
                description=row[4], quantity=row[5], min_stock_level=row[6],
                unit_price=row[7], gst_percentage=row[8], batch_number=row[9],
                expiry_date=row[10], created_at=row[11], updated_at=row[12]
            )
        return None
    
    @staticmethod
    def get_by_barcode(barcode: str):
        """Get product by barcode"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM products WHERE barcode = ?", (barcode,))
        row = cursor.fetchone()
        if row:
            return Product(
                id=row[0], name=row[1], barcode=row[2], category_id=row[3],
                description=row[4], quantity=row[5], min_stock_level=row[6],
                unit_price=row[7], gst_percentage=row[8], batch_number=row[9],
                expiry_date=row[10], created_at=row[11], updated_at=row[12]
            )
        return None
    
    @staticmethod
    def search(query: str):
        """Search products by name or barcode"""
        db = get_db()
        cursor = db.cursor()
        search_term = f"%{query}%"
        cursor.execute("""
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.name LIKE ? OR p.barcode LIKE ?
            ORDER BY p.name
        """, (search_term, search_term))
        return cursor.fetchall()
    
    @staticmethod
    def get_low_stock():
        """Get products with low stock"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT p.*, c.name as category_name
            FROM products p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.quantity <= p.min_stock_level
            ORDER BY p.quantity ASC
        """)
        return cursor.fetchall()
    
    def update_quantity(self, quantity_change: int, user_id: int = None):
        """Update product quantity"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            UPDATE products 
            SET quantity = quantity + ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (quantity_change, self.id))
        db.commit()
        log_activity(user_id, 'update', 'products', self.id, 
                    f"Quantity updated: {quantity_change}")

