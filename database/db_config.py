"""
Database configuration and connection management
Supports both SQLite and MySQL
"""
import sqlite3
import os
from typing import Optional, Union

try:
    import pymysql
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False


class DatabaseConfig:
    """Database configuration class"""
    DB_TYPE_SQLITE = 'sqlite'
    DB_TYPE_MYSQL = 'mysql'
    
    def __init__(self, db_type: str = 'sqlite', **kwargs):
        self.db_type = db_type
        self.connection = None
        
        if db_type == self.DB_TYPE_SQLITE:
            db_path = kwargs.get('db_path', 'inventory_billing.db')
            self.connection = sqlite3.connect(db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
        elif db_type == self.DB_TYPE_MYSQL and MYSQL_AVAILABLE:
            self.connection = pymysql.connect(
                host=kwargs.get('host', 'localhost'),
                user=kwargs.get('user', 'root'),
                password=kwargs.get('password', ''),
                database=kwargs.get('database', 'inventory_billing'),
                charset='utf8mb4',
                cursorclass=pymysql.cursors.DictCursor
            )
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
    
    def get_connection(self):
        """Get database connection"""
        return self.connection
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()


# Global database instance
_db_instance: Optional[DatabaseConfig] = None


def init_database(db_type: str = 'sqlite', **kwargs):
    """Initialize global database connection"""
    global _db_instance
    _db_instance = DatabaseConfig(db_type, **kwargs)
    return _db_instance


def get_db():
    """Get global database connection"""
    if _db_instance is None:
        init_database()
    return _db_instance.get_connection()


def get_db_type():
    """Get current database type"""
    if _db_instance is None:
        init_database()
    return _db_instance.db_type

