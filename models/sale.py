"""
Sale and Invoice model
"""
from datetime import datetime
from database.db_config import get_db
from utils.logger import log_activity
from models.product import Product


class Sale:
    """Sale model class"""
    
    def __init__(self, id=None, invoice_number=None, customer_id=None, user_id=None,
                 total_amount=0.0, discount_amount=0.0, gst_amount=0.0,
                 final_amount=0.0, payment_mode='Cash', status='completed',
                 created_at=None):
        self.id = id
        self.invoice_number = invoice_number
        self.customer_id = customer_id
        self.user_id = user_id
        self.total_amount = total_amount
        self.discount_amount = discount_amount
        self.gst_amount = gst_amount
        self.final_amount = final_amount
        self.payment_mode = payment_mode
        self.status = status
        self.created_at = created_at
        self.items = []
    
    @staticmethod
    def generate_invoice_number():
        """Generate unique invoice number"""
        db = get_db()
        cursor = db.cursor()
        today = datetime.now().strftime('%Y%m%d')
        cursor.execute("""
            SELECT COUNT(*) as count FROM sales 
            WHERE invoice_number LIKE ?
        """, (f'INV-{today}-%',))
        count = cursor.fetchone()[0] + 1
        return f'INV-{today}-{count:04d}'
    
    def save(self, items: list, user_id: int = None):
        """Save sale with items"""
        db = get_db()
        cursor = db.cursor()
        
        if not self.invoice_number:
            self.invoice_number = Sale.generate_invoice_number()
        
        # Insert sale
        cursor.execute("""
            INSERT INTO sales 
            (invoice_number, customer_id, user_id, total_amount, discount_amount,
             gst_amount, final_amount, payment_mode, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (self.invoice_number, self.customer_id, user_id, self.total_amount,
              self.discount_amount, self.gst_amount, self.final_amount,
              self.payment_mode, self.status))
        
        self.id = cursor.lastrowid
        
        # Insert sale items and update product quantities
        for item in items:
            cursor.execute("""
                INSERT INTO sale_items 
                (sale_id, product_id, quantity, unit_price, gst_percentage,
                 discount_percentage, subtotal)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (self.id, item['product_id'], item['quantity'], item['unit_price'],
                  item['gst_percentage'], item['discount_percentage'], item['subtotal']))
            
            # Update product quantity
            cursor.execute("""
                UPDATE products SET quantity = quantity - ? WHERE id = ?
            """, (item['quantity'], item['product_id']))
        
        db.commit()
        log_activity(user_id, 'create', 'sales', self.id, 
                    f"Invoice: {self.invoice_number} - Amount: {self.final_amount}")
        return self.id
    
    @staticmethod
    def get_by_invoice_number(invoice_number: str):
        """Get sale by invoice number"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT s.*, u.username, c.name as customer_name
            FROM sales s
            LEFT JOIN users u ON s.user_id = u.id
            LEFT JOIN customers c ON s.customer_id = c.id
            WHERE s.invoice_number = ?
        """, (invoice_number,))
        row = cursor.fetchone()
        if row:
            sale = Sale(
                id=row[0], invoice_number=row[1], customer_id=row[2],
                user_id=row[3], total_amount=row[4], discount_amount=row[5],
                gst_amount=row[6], final_amount=row[7], payment_mode=row[8],
                status=row[9], created_at=row[10]
            )
            # Get items
            cursor.execute("""
                SELECT si.*, p.name as product_name, p.barcode
                FROM sale_items si
                JOIN products p ON si.product_id = p.id
                WHERE si.sale_id = ?
            """, (sale.id,))
            sale.items = cursor.fetchall()
            return sale
        return None
    
    @staticmethod
    def get_all(limit: int = 100):
        """Get all sales"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("""
            SELECT s.*, u.username, c.name as customer_name
            FROM sales s
            LEFT JOIN users u ON s.user_id = u.id
            LEFT JOIN customers c ON s.customer_id = c.id
            ORDER BY s.created_at DESC
            LIMIT ?
        """, (limit,))
        return cursor.fetchall()
    
    @staticmethod
    def get_sales_summary(start_date: str = None, end_date: str = None):
        """Get sales summary for dashboard"""
        db = get_db()
        cursor = db.cursor()
        
        if start_date and end_date:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_sales,
                    SUM(final_amount) as total_revenue,
                    SUM(discount_amount) as total_discount,
                    SUM(gst_amount) as total_gst
                FROM sales
                WHERE DATE(created_at) BETWEEN ? AND ?
            """, (start_date, end_date))
        else:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_sales,
                    SUM(final_amount) as total_revenue,
                    SUM(discount_amount) as total_discount,
                    SUM(gst_amount) as total_gst
                FROM sales
            """)
        
        return cursor.fetchone()
    
    @staticmethod
    def get_top_products(limit: int = 10, start_date: str = None, end_date: str = None):
        """Get top selling products"""
        db = get_db()
        cursor = db.cursor()
        
        if start_date and end_date:
            cursor.execute("""
                SELECT 
                    p.name,
                    SUM(si.quantity) as total_quantity,
                    SUM(si.subtotal) as total_revenue
                FROM sale_items si
                JOIN sales s ON si.sale_id = s.id
                JOIN products p ON si.product_id = p.id
                WHERE DATE(s.created_at) BETWEEN ? AND ?
                GROUP BY p.id, p.name
                ORDER BY total_quantity DESC
                LIMIT ?
            """, (start_date, end_date, limit))
        else:
            cursor.execute("""
                SELECT 
                    p.name,
                    SUM(si.quantity) as total_quantity,
                    SUM(si.subtotal) as total_revenue
                FROM sale_items si
                JOIN products p ON si.product_id = p.id
                GROUP BY p.id, p.name
                ORDER BY total_quantity DESC
                LIMIT ?
            """, (limit,))
        
        return cursor.fetchall()

