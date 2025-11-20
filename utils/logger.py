"""
Activity logging utility
"""
from database.db_config import get_db


def log_activity(user_id: int, action: str, table_name: str = None, 
                 record_id: int = None, details: str = None):
    """Log user activity"""
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("""
        INSERT INTO activity_logs (user_id, action, table_name, record_id, details)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, action, table_name, record_id, details))
    
    db.commit()


def get_activity_logs(limit: int = 100):
    """Get recent activity logs"""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT al.*, u.username, u.full_name
        FROM activity_logs al
        LEFT JOIN users u ON al.user_id = u.id
        ORDER BY al.timestamp DESC
        LIMIT ?
    """, (limit,))
    return cursor.fetchall()

