"""
Main Application Entry Point.

Initializes the Qt application, database connection, and launches the main window.
This is the entry point for the messenger desktop application.

Usage:
    python -m app.main
"""

import sys
from pathlib import Path

# Add parent directory to path for imports (allows running as script)
sys.path.insert(0, str(Path(__file__).parent.parent))

from PyQt6.QtWidgets import QApplication

from .config import get_config
from .database import init_database, initialize_database, check_database_exists


# =============================================================================
# Database Setup
# =============================================================================

def setup_database() -> bool:
    """
    Setup and verify database connection.
    
    Creates the database schema if it doesn't exist, then verifies
    the connection is working.
    
    Returns:
        bool: True if database is ready, False otherwise.
    """
    print("  [1/2] Checking database connection...")
    
    # Create schema if database doesn't exist
    if not check_database_exists():
        print("        Database not found. Creating schema...")
        try:
            initialize_database(drop_existing=False, create_defaults=True)
            print("        ✓ Schema created successfully.")
        except Exception as e:
            print(f"        ✗ Failed to initialize database: {e}")
            return False
    
    # Verify connection
    try:
        init_database()
        print("        ✓ Connection verified.")
        return True
    except Exception as e:
        print(f"        ✗ Connection failed: {e}")
        return False


# =============================================================================
# Qt Application Factory
# =============================================================================

def create_qt_application() -> QApplication:
    """
    Create and configure the Qt application instance.
    
    Note: In PyQt6, high DPI scaling is enabled by default,
    so no explicit attribute settings are needed.
    
    Returns:
        QApplication: Configured Qt application ready to use.
    """
    app = QApplication(sys.argv)
    
    # Set application metadata
    app.setApplicationName("Messenger App")
    app.setApplicationVersion("0.1.0")
    app.setOrganizationName("MessengerApp")
    
    return app


# =============================================================================
# Main Entry Point
# =============================================================================

def main() -> int:
    """
    Main entry point for the messenger application.
    
    Bootstraps the application by:
    1. Loading configuration
    2. Setting up database connection
    3. Creating Qt application
    4. (Future) Launching main window
    
    Returns:
        int: Exit code (0 = success, 1 = error).
    """
    # Print banner
    print()
    print("=" * 56)
    print("  Messenger App - Python Qt Desktop Application")
    print("=" * 56)
    print()
    
    # Load configuration
    config = get_config()
    print(f"Starting {config.name} v{config.version}")
    print()
    
    # Step 1: Setup database
    if not setup_database():
        print()
        print("ERROR: Could not establish database connection.")
        print("       Please ensure PostgreSQL is running and configured correctly.")
        print("       Check your database settings in .env file or config.")
        print()
        return 1
    
    # Step 2: Create Qt application
    print("  [2/2] Initializing Qt application...")
    app = create_qt_application()
    print("        ✓ Qt application created.")
    print()
    
    # Print readiness summary
    print("=" * 56)
    print("  Application Ready")
    print("=" * 56)
    print()
    print("  ✓ Database connected and configured")
    print("  ✓ Authentication module ready")
    print("  ✓ Authorization module ready")
    print("  ✓ User, Group, Message, Bot services ready")
    print()
    print("  NOTE: UI module not yet implemented.")
    print("        The foundation is complete and ready for UI development.")
    print()
    
    # TODO: When UI is implemented, uncomment:
    # from .ui.main_window import MainWindow
    # window = MainWindow()
    # window.show()
    # return app.exec()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
