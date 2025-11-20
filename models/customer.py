"""
Customer model
"""
from database.db_config import get_db
from utils.logger import log_activity


class Customer:
    """Customer model class"""
    
    def __init__(self, id=None, name=None, phone=None, email=None,
                 address=None, gstin=None, created_at=None):
        self.id = id
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
        self.gstin = gstin
        self.created_at = created_at
    
    def save(self, user_id: int = None):
        """Save customer"""
        db = get_db()
        cursor = db.cursor()
        
        if self.id:
            cursor.execute("""
                UPDATE customers 
                SET name=?, phone=?, email=?, address=?, gstin=?
                WHERE id=?
            """, (self.name, self.phone, self.email, self.address, self.gstin, self.id))
            action = 'update'
        else:
            cursor.execute("""
                INSERT INTO customers (name, phone, email, address, gstin)
                VALUES (?, ?, ?, ?, ?)
            """, (self.name, self.phone, self.email, self.address, self.gstin))
            self.id = cursor.lastrowid
            action = 'create'
        
        db.commit()
        log_activity(user_id, action, 'customers', self.id, f"Customer: {self.name}")
        return self.id
    
    def delete(self, user_id: int = None):
        """Delete customer"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM customers WHERE id=?", (self.id,))
        db.commit()
        log_activity(user_id, 'delete', 'customers', self.id, f"Deleted customer: {self.name}")
    
    @staticmethod
    def get_all():
        """Get all customers"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM customers ORDER BY name")
        return cursor.fetchall()
    
    @staticmethod
    def get_by_id(customer_id: int):
        """Get customer by ID"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = cursor.fetchone()
        if row:
            return Customer(
                id=row[0], name=row[1], phone=row[2], email=row[3],
                address=row[4], gstin=row[5], created_at=row[6]
            )
        return None
    
    @staticmethod
    def search(query: str):
        """Search customers by name or phone"""
        db = get_db()
        cursor = db.cursor()
        search_term = f"%{query}%"
        cursor.execute("""
            SELECT * FROM customers 
            WHERE name LIKE ? OR phone LIKE ?
            ORDER BY name
        """, (search_term, search_term))
        return cursor.fetchall()

