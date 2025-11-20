"""
Category model
"""
from database.db_config import get_db
from utils.logger import log_activity


class Category:
    """Category model class"""
    
    def __init__(self, id=None, name=None, description=None, created_at=None):
        self.id = id
        self.name = name
        self.description = description
        self.created_at = created_at
    
    def save(self, user_id: int = None):
        """Save category"""
        db = get_db()
        cursor = db.cursor()
        
        if self.id:
            cursor.execute("""
                UPDATE categories SET name=?, description=? WHERE id=?
            """, (self.name, self.description, self.id))
            action = 'update'
        else:
            cursor.execute("""
                INSERT INTO categories (name, description) VALUES (?, ?)
            """, (self.name, self.description))
            self.id = cursor.lastrowid
            action = 'create'
        
        db.commit()
        log_activity(user_id, action, 'categories', self.id, f"Category: {self.name}")
        return self.id
    
    def delete(self, user_id: int = None):
        """Delete category"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM categories WHERE id=?", (self.id,))
        db.commit()
        log_activity(user_id, 'delete', 'categories', self.id, f"Deleted category: {self.name}")
    
    @staticmethod
    def get_all():
        """Get all categories"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        return cursor.fetchall()
    
    @staticmethod
    def get_by_id(category_id: int):
        """Get category by ID"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        row = cursor.fetchone()
        if row:
            return Category(id=row[0], name=row[1], description=row[2], created_at=row[3])
        return None

