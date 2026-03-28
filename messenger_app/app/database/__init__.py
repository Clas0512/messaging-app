"""
Database Package.

Provides database connection management, schema initialization,
and ORM models for the messenger application.
"""

from .connection import (
    get_engine,
    get_session,
    get_session_factory,
    close_database,
    init_database,
    check_database_exists,
)
from .init_db import initialize_database, create_tables, drop_tables
from .models import (
    Base,
    User,
    UserProfile,
    Role,
    Permission,
    UserRole,
    RolePermission,
    Group,
    GroupMember,
    GroupRole,
    Message,
    DirectMessage,
    GroupMessage,
    Bot,
    BotFeature,
    BotConfig,
    Feature,
    File,
    FileType,
)

__all__ = [
    # Connection
    "get_engine",
    "get_session",
    "get_session_factory",
    "close_database",
    "init_database",
    "check_database_exists",
    # Init
    "initialize_database",
    "create_tables",
    "drop_tables",
    # Models
    "Base",
    "User",
    "UserProfile",
    "Role",
    "Permission",
    "UserRole",
    "RolePermission",
    "Group",
    "GroupMember",
    "GroupRole",
    "Message",
    "DirectMessage",
    "GroupMessage",
    "Bot",
    "BotFeature",
    "BotConfig",
    "Feature",
    "File",
    "FileType",
]
