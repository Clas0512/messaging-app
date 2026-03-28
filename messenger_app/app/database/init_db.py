"""
Database Initialization Module.

Provides functions to create, drop, and initialize the database schema,
including default data (system roles, permissions, features).
"""

from typing import Optional

from sqlalchemy import text, inspect
from sqlalchemy.orm import Session

from .connection import get_engine, get_session
from .models import (
    Base,
    Role,
    Permission,
    Feature,
    User,
    UserProfile,
    Group,
    GroupRole,
    GroupMember,
    GroupMessage,
    DirectMessage,
    Bot,
    BotConfig,
    BotFeature,
    MessageType,
    BotType,
)

from ..config import get_config


def create_tables() -> None:
    """
    Create all database tables.
    
    This will create all tables defined in the models module.
    Does not affect existing tables.
    """
    engine = get_engine()
    Base.metadata.create_all(engine)
    print("Database tables created successfully.")


def drop_tables() -> None:
    """
    Drop all database tables.
    
    WARNING: This will delete all data!
    """
    engine = get_engine()
    Base.metadata.drop_all(engine)
    print("Database tables dropped.")


def initialize_database(drop_existing: bool = False, create_defaults: bool = True) -> None:
    """
    Initialize the database with tables and default data.
    
    Args:
        drop_existing: If True, drop existing tables first (WARNING: data loss)
        create_defaults: If True, create default roles, permissions, and features
    
    Example:
        initialize_database()  # Safe initialization
        initialize_database(drop_existing=True)  # Fresh start (dev only)
    """
    if drop_existing:
        print("WARNING: Dropping existing tables...")
        drop_tables()
    
    print("Creating database tables...")
    create_tables()
    
    if create_defaults:
        print("Creating default data...")
        _create_default_data()
    
    print("Database initialization complete.")


def _create_default_data() -> None:
    """Create default system data (roles, permissions, features)."""
    with get_session() as session:
        # Create default permissions
        default_permissions = _get_default_permissions()
        permission_map = {}
        
        for perm_data in default_permissions:
            existing = session.query(Permission).filter_by(name=perm_data['name']).first()
            if not existing:
                perm = Permission(**perm_data)
                session.add(perm)
                session.flush()
                permission_map[perm_data['name']] = perm
            else:
                permission_map[perm_data['name']] = existing
        
        # Create default roles
        default_roles = _get_default_roles()
        role_map = {}
        
        for role_data in default_roles:
            existing = session.query(Role).filter_by(name=role_data['name']).first()
            if not existing:
                role = Role(
                    name=role_data['name'],
                    description=role_data['description'],
                    is_system=role_data.get('is_system', False),
                )
                session.add(role)
                session.flush()
                role_map[role_data['name']] = role
                
                # Assign permissions to role
                for perm_name in role_data.get('permissions', []):
                    if perm_name in permission_map:
                        role.permissions.append(permission_map[perm_name])
            else:
                role_map[role_data['name']] = existing
        
        # Create default bot features
        default_features = _get_default_features()
        
        for feat_data in default_features:
            existing = session.query(Feature).filter_by(name=feat_data['name']).first()
            if not existing:
                feat = Feature(**feat_data)
                session.add(feat)
        
        session.commit()
        print("Default data created.")


def _get_default_permissions() -> list:
    """Get list of default system permissions."""
    return [
        # User permissions
        {'name': 'user:create', 'resource': 'user', 'action': 'create', 'description': 'Create new users'},
        {'name': 'user:read', 'resource': 'user', 'action': 'read', 'description': 'View user information'},
        {'name': 'user:update', 'resource': 'user', 'action': 'update', 'description': 'Update user information'},
        {'name': 'user:delete', 'resource': 'user', 'action': 'delete', 'description': 'Delete users'},
        {'name': 'user:ban', 'resource': 'user', 'action': 'ban', 'description': 'Ban/unban users'},
        
        # Group permissions
        {'name': 'group:create', 'resource': 'group', 'action': 'create', 'description': 'Create new groups'},
        {'name': 'group:read', 'resource': 'group', 'action': 'read', 'description': 'View group information'},
        {'name': 'group:update', 'resource': 'group', 'action': 'update', 'description': 'Update group settings'},
        {'name': 'group:delete', 'resource': 'group', 'action': 'delete', 'description': 'Delete groups'},
        {'name': 'group:manage_members', 'resource': 'group', 'action': 'manage_members', 'description': 'Manage group members'},
        {'name': 'group:manage_roles', 'resource': 'group', 'action': 'manage_roles', 'description': 'Manage group roles'},
        
        # Message permissions
        {'name': 'message:create', 'resource': 'message', 'action': 'create', 'description': 'Send messages'},
        {'name': 'message:read', 'resource': 'message', 'action': 'read', 'description': 'Read messages'},
        {'name': 'message:update', 'resource': 'message', 'action': 'update', 'description': 'Edit own messages'},
        {'name': 'message:delete', 'resource': 'message', 'action': 'delete', 'description': 'Delete messages'},
        {'name': 'message:moderate', 'resource': 'message', 'action': 'moderate', 'description': 'Moderate messages (delete others)'},
        
        # Bot permissions
        {'name': 'bot:create', 'resource': 'bot', 'action': 'create', 'description': 'Create bots'},
        {'name': 'bot:read', 'resource': 'bot', 'action': 'read', 'description': 'View bot information'},
        {'name': 'bot:update', 'resource': 'bot', 'action': 'update', 'description': 'Update bot configuration'},
        {'name': 'bot:delete', 'resource': 'bot', 'action': 'delete', 'description': 'Delete bots'},
        {'name': 'bot:manage_features', 'resource': 'bot', 'action': 'manage_features', 'description': 'Enable/disable bot features'},
        
        # Admin permissions
        {'name': 'admin:access', 'resource': 'admin', 'action': 'access', 'description': 'Access admin panel'},
        {'name': 'admin:manage_roles', 'resource': 'admin', 'action': 'manage_roles', 'description': 'Manage system roles'},
        {'name': 'admin:manage_permissions', 'resource': 'admin', 'action': 'manage_permissions', 'description': 'Manage permissions'},
    ]


def _get_default_roles() -> list:
    """Get list of default system roles."""
    return [
        {
            'name': 'admin',
            'description': 'System administrator with full access',
            'is_system': True,
            'permissions': [
                'user:create', 'user:read', 'user:update', 'user:delete', 'user:ban',
                'group:create', 'group:read', 'group:update', 'group:delete',
                'group:manage_members', 'group:manage_roles',
                'message:create', 'message:read', 'message:update', 'message:delete', 'message:moderate',
                'bot:create', 'bot:read', 'bot:update', 'bot:delete', 'bot:manage_features',
                'admin:access', 'admin:manage_roles', 'admin:manage_permissions',
            ],
        },
        {
            'name': 'moderator',
            'description': 'Moderator with content management abilities',
            'is_system': True,
            'permissions': [
                'user:read',
                'group:read', 'group:manage_members',
                'message:create', 'message:read', 'message:moderate',
                'bot:read',
            ],
        },
        {
            'name': 'user',
            'description': 'Standard user with basic permissions',
            'is_system': True,
            'permissions': [
                'user:read',
                'group:create', 'group:read',
                'message:create', 'message:read',
                'bot:create', 'bot:read',
            ],
        },
        {
            'name': 'guest',
            'description': 'Limited guest access',
            'is_system': True,
            'permissions': [
                'user:read',
                'group:read',
                'message:read',
            ],
        },
    ]


def _get_default_features() -> list:
    """Get list of default bot features."""
    return [
        {
            'name': 'auto_responder',
            'description': 'Automatically respond to keywords or phrases',
            'feature_type': 'automation',
            'default_config': '{"triggers": [], "responses": []}',
        },
        {
            'name': 'welcome_message',
            'description': 'Send welcome message to new members',
            'feature_type': 'event_handler',
            'default_config': '{"message": "Welcome to the group!", "enabled": true}',
        },
        {
            'name': 'moderation',
            'description': 'Basic message moderation (filter, auto-delete)',
            'feature_type': 'moderation',
            'default_config': '{"banned_words": [], "max_message_length": 2000}',
        },
        {
            'name': 'scheduler',
            'description': 'Schedule messages to be sent at specific times',
            'feature_type': 'automation',
            'default_config': '{"schedules": []}',
        },
        {
            'name': 'analytics',
            'description': 'Track group activity and generate reports',
            'feature_type': 'analytics',
            'default_config': '{"track_messages": true, "track_members": true}',
        },
        {
            'name': 'custom_commands',
            'description': 'Define custom commands for the bot',
            'feature_type': 'command',
            'default_config': '{"commands": {}}',
        },
    ]


def seed_test_data() -> None:
    """
    Seed the database with test data for development.
    
    WARNING: Only use in development environments!
    """
    config = get_config()
    if not config.debug:
        raise RuntimeError("Cannot seed test data in non-debug mode!")
    
    with get_session() as session:
        # Create a test user
        from ..auth.authentication import hash_password
        
        test_user = User(
            special_id="*00001",
            email="test@example.com",
            username="testuser",
            password_hash=hash_password("TestPass123!"),
            is_verified=True,
        )
        session.add(test_user)
        session.flush()
        
        profile = UserProfile(
            user_id=test_user.id,
            nickname="Test User",
            bio="This is a test user for development.",
        )
        session.add(profile)
        
        # Assign 'user' role
        user_role = session.query(Role).filter_by(name='user').first()
        if user_role:
            test_user.roles.append(user_role)
        
        # Create a test group
        test_group = Group(
            name="Test Group",
            description="A group for testing",
            creator_id=test_user.id,
        )
        session.add(test_group)
        session.flush()
        
        # Add creator as admin
        admin_role = session.query(GroupRole).filter_by(group_id=test_group.id, name='admin').first()
        if not admin_role:
            admin_role = GroupRole(
                group_id=test_group.id,
                name='admin',
                description='Group administrator',
                can_manage_members=True,
                can_manage_messages=True,
                can_manage_bots=True,
                can_invite=True,
            )
            session.add(admin_role)
            session.flush()
        
        membership = GroupMember(
            group_id=test_group.id,
            user_id=test_user.id,
            group_role_id=admin_role.id,
        )
        session.add(membership)
        
        session.commit()
        print("Test data seeded successfully.")
