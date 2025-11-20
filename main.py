"""
Main entry point for Inventory & Billing Management System
"""
from database.db_config import init_database
from database.schema import create_tables, init_default_data
from views.login_window import LoginWindow
from views.main_window import MainWindow


def main():
    """Main function"""
    # Initialize database
    print("Initializing database...")
    init_database()
    create_tables()
    init_default_data()
    
    # Show login window
    def on_login_success(user):
        """Callback when login is successful"""
        main_window = MainWindow(user)
        main_window.run()
    
    login_window = LoginWindow(on_login_success)
    login_window.run()


if __name__ == '__main__':
    main()

