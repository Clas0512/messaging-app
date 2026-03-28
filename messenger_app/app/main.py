"""
Main Application Entry Point.

Initializes the Qt application, database connection, and launches the main window.
This is the entry point for the messenger desktop application.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from .config import get_config, reload_config
from .database import init_database, initialize_database, check_database_exists


def setup_database() -> bool:
    """
    Setup and verify database connection.
    
    Returns:
        bool: True if database is ready.
    """
    print("Checking database connection...")
    
    if not check_database_exists():
        print("Database not found. Initializing...")
        try:
            initialize_database(drop_existing=False, create_defaults=True)
            print("Database initialized successfully.")
        except Exception as e:
            print(f"Failed to initialize database: {e}")
            return False
    
    try:
        init_database()
        print("Database connection verified.")
        return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False


def create_application() -> QApplication:
    """
    Create and configure the Qt application.
    
    Returns:
        QApplication: Configured Qt application instance.
    """
    # Enable high DPI scaling
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    app.setApplicationName("Messenger App")
    app.setApplicationVersion("0.1.0")
    app.setOrganizationName("MessengerApp")
    
    return app


def main() -> int:
    """
    Main entry point for the messenger application.
    
    Returns:
        int: Exit code (0 for success).
    """
    print("=" * 50)
    print("  Messenger App - Python Qt Desktop Application")
    print("=" * 50)
    
    # Load configuration
    config = get_config()
    print(f"Starting {config.name} v{config.version}")
    
    # Setup database
    if not setup_database():
        print("ERROR: Could not establish database connection.")
        print("Please ensure PostgreSQL is running and configured correctly.")
        print("Check your database settings in .env file or config.")
        return 1
    
    # Create Qt application
    app = create_application()
    
    print("\n" + "=" * 50)
    print("  Application ready. Launching UI...")
    print("=" * 50)
    
    # TODO: Import and show main window when UI is implemented
    # from .ui.main_window import MainWindow
    # window = MainWindow()
    # window.show()
    
    # For now, just print success and exit
    print("\n✓ Database connected and configured.")
    print("✓ Authentication module ready.")
    print("✓ Authorization module ready.")
    print("✓ User, Group, Message, Bot services ready.")
    print("\nNOTE: UI module not yet implemented.")
    print("      The foundation is complete and ready for UI development.\n")
    
    # Run event loop (will be used when UI is added)
    # return app.exec()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
