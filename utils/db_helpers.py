"""
Database helper functions for handling different database types
"""
from database.db_config import get_db_type


def get_row_value(row, index_or_key):
    """
    Get value from database row (handles tuple, dict, and sqlite3.Row)
    
    Args:
        row: Database row (tuple/sqlite3.Row for SQLite, dict for MySQL)
        index_or_key: Index (int) for tuple/Row or key (str) for dict
    
    Returns:
        Value from row
    """
    if isinstance(row, dict):
        return row.get(index_or_key)
    elif hasattr(row, 'keys'):  # sqlite3.Row object
        # sqlite3.Row can be accessed by index or column name
        if isinstance(index_or_key, str):
            try:
                return row[index_or_key]
            except (KeyError, IndexError):
                return None
        else:
            return row[index_or_key] if index_or_key < len(row) else None
    elif isinstance(row, (tuple, list)):
        return row[index_or_key] if index_or_key < len(row) else None
    return None


def row_to_dict(row, columns):
    """
    Convert database row to dictionary
    
    Args:
        row: Database row
        columns: List of column names
    
    Returns:
        Dictionary with column names as keys
    """
    if isinstance(row, dict):
        return row
    elif isinstance(row, (tuple, list)):
        return {col: row[i] if i < len(row) else None for i, col in enumerate(columns)}
    return {}


def get_param_placeholder():
    """
    Get parameter placeholder based on database type
    SQLite uses ?, MySQL uses %s
    """
    return '%s' if get_db_type() == 'mysql' else '?'
