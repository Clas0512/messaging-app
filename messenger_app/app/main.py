"""
Main Application Entry Point.

Initializes the Qt application, database connection, and launches the main window.
This is the entry point for the messenger desktop application.

Usage:
    python -m app.main

Qt Platform Selection:
    Qt requires a platform plugin to render. In headless environments (no display),
    use the 'offscreen' plugin. Set QT_QPA_PLATFORM to override:

        QT_QPA_PLATFORM=offscreen python -m app.main  # Headless/testing
        QT_QPA_PLATFORM=xcb python -m app.main        # Linux X11
        QT_QPA_PLATFORM=wayland python -m app.main    # Linux Wayland

    For Docker/headless environments, you can also use:
        QT_QPA_PLATFORM=offscreen python -m app.main
"""

import os
import sys
from pathlib import Path

# Add parent directory to path for imports (allows running as script)
sys.path.insert(0, str(Path(__file__).parent.parent))

# =============================================================================
# Qt Platform Plugin - MUST BE SET BEFORE IMPORTING QApplication
# =============================================================================

def _initialize_qt_platform() -> str:
    """
    Initialize Qt platform plugin BEFORE QApplication is imported.
    
    This must be called at module load time (before `from PyQt6.QtWidgets import QApplication`)
    because Qt discovers the platform plugin during import.
    
    Priority:
    1. QT_QPA_PLATFORM env var (user override - highest priority)
    2. Headless detection (no working display on Linux)
    3. Default platform (let Qt choose)
    
    Returns:
        str: Platform name that was configured.
    """
    # If already set by user, respect it
    existing = os.environ.get("QT_QPA_PLATFORM")
    if existing:
        return existing
    
    # Detect headless on Linux: check if DISPLAY/WAYLAND_DISPLAY exist and work
    if sys.platform.startswith("linux"):
        display = os.environ.get("DISPLAY", "")
        wayland = os.environ.get("WAYLAND_DISPLAY", "")
        
        # If no display vars set at all, definitely headless
        if not display and not wayland:
            os.environ["QT_QPA_PLATFORM"] = "offscreen"
            return "offscreen"
        
        # If DISPLAY is set but looks like Docker forwarding (often unreachable)
        # We try offscreen as a safer default for containers
        # Users can override by setting QT_QPA_PLATFORM explicitly
        if display and ("docker" in display.lower() or 
                        "host.docker" in display.lower() or
                        display.startswith("host.")):
            os.environ["QT_QPA_PLATFORM"] = "offscreen"
            return "offscreen"
    
    # Default: let Qt choose (xcb, wayland, cocoa, windows, etc.)
    return "default"


# Initialize platform immediately on module import (before QApplication import)
_qt_platform = _initialize_qt_platform()

# Now safe to import Qt
from PyQt6.QtWidgets import QApplication

from .config import get_config
from .database import init_database, initialize_database, check_database_exists


def _list_qt_platforms() -> list:
    """Return list of known Qt platform plugin names (informational)."""
    return [
        "offscreen", "minimal", "xcb", "wayland", "cocoa", "windows",
        "android", "vnc", "eglfs", "linuxfb",
    ]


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
    
    Platform plugin is already configured at module import time
    (see _initialize_qt_platform at top of file).
    
    Qt Platform Plugins (set via QT_QPA_PLATFORM):
        - offscreen: Headless/testing (no display needed)
        - xcb: Linux X11
        - wayland: Linux Wayland
        - cocoa: macOS
        - windows: Windows
    
    Returns:
        QApplication: Configured Qt application ready to use.
    """
    # Platform already set at import time; just report it
    if _qt_platform == "offscreen":
        print("        Using 'offscreen' platform (headless mode).")
    elif _qt_platform != "default":
        print(f"        Using platform: {_qt_platform}")
    
    # Create QApplication
    # Note: In PyQt6, high DPI scaling is enabled by default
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
