"""
User model and authentication
"""
import hashlib
from datetime import datetime
from database.db_config import get_db
from utils.logger import log_activity


class User:
    """User model class"""
    
    def __init__(self, id=None, username=None, password=None, role='staff', 
                 full_name=None, email=None, created_at=None, is_active=1):
        self.id = id
        self.username = username
        self.password = password
        self.role = role
        self.full_name = full_name
        self.email = email
        self.created_at = created_at
        self.is_active = is_active
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def authenticate(username: str, password: str) -> 'User':
        """Authenticate user"""
        db = get_db()
        cursor = db.cursor()
        
        password_hash = User.hash_password(password)
        cursor.execute("""
            SELECT * FROM users 
            WHERE username = ? AND password = ? AND is_active = 1
        """, (username, password_hash))
        
        row = cursor.fetchone()
        if row:
            user = User(
                id=row[0],
                username=row[1],
                role=row[3],
                full_name=row[4],
                email=row[5],
                created_at=row[6],
                is_active=row[7]
            )
            log_activity(user.id, 'login', 'users', user.id, f"User {username} logged in")
            return user
        return None
    
    @staticmethod
    def create(username: str, password: str, role: str = 'staff', 
               full_name: str = None, email: str = None, current_user_id: int = None):
        """Create new user"""
        db = get_db()
        cursor = db.cursor()
        
        password_hash = User.hash_password(password)
        cursor.execute("""
            INSERT INTO users (username, password, role, full_name, email)
            VALUES (?, ?, ?, ?, ?)
        """, (username, password_hash, role, full_name, email))
        
        user_id = cursor.lastrowid
        db.commit()
        
        log_activity(current_user_id, 'create', 'users', user_id, f"Created user: {username}")
        return user_id
    
    @staticmethod
    def get_all():
        """Get all users"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE is_active = 1 ORDER BY username")
        return cursor.fetchall()
    
    @staticmethod
    def get_by_id(user_id: int):
        """Get user by ID"""
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            return User(
                id=row[0],
                username=row[1],
                role=row[3],
                full_name=row[4],
                email=row[5],
                created_at=row[6],
                is_active=row[7]
            )
        return None

