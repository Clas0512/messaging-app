"""
Database Models Module.

SQLAlchemy ORM models defining the complete database schema for the
messenger application including users, groups, messages, and bots.
"""

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, ForeignKey,
    Table, Enum, UniqueConstraint, Index
)
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func


Base = declarative_base()


# ============================================================================
# Association Tables (Many-to-Many relationships)
# ============================================================================

user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
)

role_permissions = Table(
    'role_permissions',
    Base.metadata,
    Column('role_id', Integer, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    Column('permission_id', Integer, ForeignKey('permissions.id', ondelete='CASCADE'), primary_key=True),
)

group_members = Table(
    'group_members',
    Base.metadata,
    Column('group_id', Integer, ForeignKey('groups.id', ondelete='CASCADE'), primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('group_role_id', Integer, ForeignKey('group_roles.id', ondelete='SET NULL'), nullable=True),
    Column('joined_at', DateTime(timezone=True), server_default=func.now()),
    Column('is_active', Boolean, default=True),
)

bot_features = Table(
    'bot_features',
    Base.metadata,
    Column('bot_id', Integer, ForeignKey('bots.id', ondelete='CASCADE'), primary_key=True),
    Column('feature_id', Integer, ForeignKey('features.id', ondelete='CASCADE'), primary_key=True),
    Column('enabled', Boolean, default=True),
    Column('config', Text, nullable=True),  # JSON config for the feature
)


# ============================================================================
# Enums
# ============================================================================

class MessageType(enum.Enum):
    """Types of messages."""
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"
    SYSTEM = "system"


class BotType(enum.Enum):
    """Types of bots."""
    AUTOMATION = "automation"
    MODERATION = "moderation"
    NOTIFICATION = "notification"
    CUSTOM = "custom"


class FileType(enum.Enum):
    """Types of uploaded files."""
    PROFILE_PHOTO = "profile_photo"
    AVATAR = "avatar"
    MESSAGE_ATTACHMENT = "message_attachment"
    OTHER = "other"


# ============================================================================
# User Models
# ============================================================================

class User(Base):
    """User account model for authentication."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    special_id = Column(String(20), unique=True, nullable=False, index=True)  # e.g., "*12345"
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    
    # Account status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_banned = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    sent_direct_messages = relationship("DirectMessage", foreign_keys="DirectMessage.sender_id", back_populates="sender")
    received_direct_messages = relationship("DirectMessage", foreign_keys="DirectMessage.receiver_id", back_populates="receiver")
    group_memberships = relationship("GroupMember", back_populates="user", cascade="all, delete-orphan")
    created_groups = relationship("Group", back_populates="creator")
    owned_bots = relationship("Bot", back_populates="owner")
    
    def __repr__(self):
        return f"<User(special_id='{self.special_id}', username='{self.username}')>"


class UserProfile(Base):
    """User profile with public information."""
    __tablename__ = 'user_profiles'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    
    # Profile information
    nickname = Column(String(100), nullable=False)
    bio = Column(Text, nullable=True)
    profile_photo_path = Column(String(500), nullable=True)  # Path to uploaded photo
    
    # Privacy settings
    show_email = Column(Boolean, default=False)
    show_online_status = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="profile")
    
    def __repr__(self):
        return f"<UserProfile(user_id={self.user_id}, nickname='{self.nickname}')>"


# ============================================================================
# Authorization Models
# ============================================================================

class Role(Base):
    """Role for role-based access control."""
    __tablename__ = 'roles'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    is_system = Column(Boolean, default=False)  # System roles cannot be deleted
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    users = relationship("User", secondary=user_roles, back_populates="roles")
    permissions = relationship("Permission", secondary=role_permissions, back_populates="roles")
    
    def __repr__(self):
        return f"<Role(name='{self.name}')>"


class Permission(Base):
    """Permission that can be assigned to roles."""
    __tablename__ = 'permissions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    resource = Column(String(50), nullable=False)  # e.g., 'group', 'message', 'user'
    action = Column(String(50), nullable=False)    # e.g., 'create', 'read', 'update', 'delete'
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    roles = relationship("Role", secondary=role_permissions, back_populates="permissions")
    
    def __repr__(self):
        return f"<Permission(name='{self.name}', resource='{self.resource}', action='{self.action}')>"


class UserRole(Base):
    """Association table for user-role relationship (with extra fields)."""
    __tablename__ = 'user_roles_extended'
    
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    role_id = Column(Integer, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    assigned_by = Column(Integer, ForeignKey('users.id'), nullable=True)


class RolePermission(Base):
    """Association table for role-permission relationship."""
    __tablename__ = 'role_permissions_extended'
    
    role_id = Column(Integer, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True)
    permission_id = Column(Integer, ForeignKey('permissions.id', ondelete='CASCADE'), primary_key=True)
    granted_at = Column(DateTime(timezone=True), server_default=func.now())


# ============================================================================
# Group Models
# ============================================================================

class Group(Base):
    """Group/Community model."""
    __tablename__ = 'groups'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    avatar_path = Column(String(500), nullable=True)
    
    # Privacy settings
    is_private = Column(Boolean, default=False)
    invite_code = Column(String(20), unique=True, nullable=True)
    
    # Ownership
    creator_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    creator = relationship("User", back_populates="created_groups")
    members = relationship("GroupMember", back_populates="group", cascade="all, delete-orphan")
    messages = relationship("GroupMessage", back_populates="group", cascade="all, delete-orphan")
    bots = relationship("Bot", back_populates="group", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Group(name='{self.name}', id={self.id})>"


class GroupRole(Base):
    """Roles within a group (e.g., admin, moderator, member)."""
    __tablename__ = 'group_roles'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer, ForeignKey('groups.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(50), nullable=False)
    description = Column(Text, nullable=True)
    
    # Permissions as bit flags or JSON (simplified here)
    can_manage_members = Column(Boolean, default=False)
    can_manage_messages = Column(Boolean, default=False)
    can_manage_bots = Column(Boolean, default=False)
    can_invite = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    group = relationship("Group")
    members = relationship("GroupMember", back_populates="group_role")
    
    __table_args__ = (
        UniqueConstraint('group_id', 'name', name='uq_group_role_name'),
    )
    
    def __repr__(self):
        return f"<GroupRole(group_id={self.group_id}, name='{self.name}')>"


class GroupMember(Base):
    """Membership of a user in a group."""
    __tablename__ = 'group_members_extended'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer, ForeignKey('groups.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    group_role_id = Column(Integer, ForeignKey('group_roles.id', ondelete='SET NULL'), nullable=True)
    
    joined_at = Column(DateTime(timezone=True), server_default=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    group = relationship("Group", back_populates="members")
    user = relationship("User", back_populates="group_memberships")
    group_role = relationship("GroupRole", back_populates="members")
    
    __table_args__ = (
        UniqueConstraint('group_id', 'user_id', name='uq_group_member'),
    )
    
    def __repr__(self):
        return f"<GroupMember(group_id={self.group_id}, user_id={self.user_id})>"


# ============================================================================
# Message Models
# ============================================================================

class Message(Base):
    """Base message model (abstract-like, for inheritance)."""
    __tablename__ = 'messages'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    content = Column(Text, nullable=False)
    message_type = Column(Enum(MessageType), default=MessageType.TEXT)
    
    # For file/image messages
    attachment_path = Column(String(500), nullable=True)
    
    # Status
    is_deleted = Column(Boolean, default=False)
    is_edited = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    edited_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    sender = relationship("User")
    
    __mapper_args__ = {
        'polymorphic_identity': 'base',
        'polymorphic_on': 'message_type',
    }
    
    def __repr__(self):
        return f"<Message(id={self.id}, type={self.message_type.value})>"


class DirectMessage(Base):
    """Direct message between two users."""
    __tablename__ = 'direct_messages'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    receiver_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    content = Column(Text, nullable=False)
    message_type = Column(Enum(MessageType), default=MessageType.TEXT)
    attachment_path = Column(String(500), nullable=True)
    
    is_deleted = Column(Boolean, default=False)
    is_edited = Column(Boolean, default=False)
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime(timezone=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    edited_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_direct_messages")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_direct_messages")
    
    __table_args__ = (
        Index('idx_dm_sender_receiver', 'sender_id', 'receiver_id'),
        Index('idx_dm_created', 'created_at'),
    )
    
    def __repr__(self):
        return f"<DirectMessage(from={self.sender_id}, to={self.receiver_id})>"


class GroupMessage(Base):
    """Message in a group."""
    __tablename__ = 'group_messages'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer, ForeignKey('groups.id', ondelete='CASCADE'), nullable=False)
    sender_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    content = Column(Text, nullable=False)
    message_type = Column(Enum(MessageType), default=MessageType.TEXT)
    attachment_path = Column(String(500), nullable=True)
    
    # Reply support
    reply_to_id = Column(Integer, ForeignKey('group_messages.id'), nullable=True)
    
    is_deleted = Column(Boolean, default=False)
    is_edited = Column(Boolean, default=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    edited_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    group = relationship("Group", back_populates="messages")
    sender = relationship("User")
    reply_to = relationship("GroupMessage", remote_side=[id])
    
    __table_args__ = (
        Index('idx_gm_group_created', 'group_id', 'created_at'),
    )
    
    def __repr__(self):
        return f"<GroupMessage(group_id={self.group_id}, sender_id={self.sender_id})>"


# ============================================================================
# Bot Models
# ============================================================================

class Feature(Base):
    """Available bot features that can be enabled."""
    __tablename__ = 'features'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    feature_type = Column(String(50), nullable=False)  # e.g., 'command', 'event_handler', 'automation'
    
    # Default configuration (JSON schema or default values)
    default_config = Column(Text, nullable=True)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    bots = relationship("Bot", secondary=bot_features, back_populates="features")
    
    def __repr__(self):
        return f"<Feature(name='{self.name}', type='{self.feature_type}')>"


class Bot(Base):
    """Bot entity that belongs to a group."""
    __tablename__ = 'bots'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    avatar_path = Column(String(500), nullable=True)
    
    # Bot type and ownership
    bot_type = Column(Enum(BotType), default=BotType.CUSTOM)
    group_id = Column(Integer, ForeignKey('groups.id', ondelete='CASCADE'), nullable=False)
    owner_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    
    # Bot status
    is_active = Column(Boolean, default=True)
    is_public = Column(Boolean, default=False)  # Can be added to other groups?
    
    # Configuration (JSON)
    config = Column(Text, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    group = relationship("Group", back_populates="bots")
    owner = relationship("User", back_populates="owned_bots")
    features = relationship("Feature", secondary=bot_features, back_populates="bots")
    
    __table_args__ = (
        Index('idx_bot_group', 'group_id'),
    )
    
    def __repr__(self):
        return f"<Bot(name='{self.name}', group_id={self.group_id})>"


class BotConfig(Base):
    """Detailed bot configuration settings."""
    __tablename__ = 'bot_configs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    bot_id = Column(Integer, ForeignKey('bots.id', ondelete='CASCADE'), unique=True, nullable=False)
    
    # Command prefix (e.g., "!", "/")
    command_prefix = Column(String(5), default="!")
    
    # Response settings
    respond_to_mentions = Column(Boolean, default=True)
    respond_to_commands = Column(Boolean, default=True)
    
    # Logging
    log_actions = Column(Boolean, default=True)
    
    # Custom data (JSON)
    custom_settings = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    bot = relationship("Bot", uselist=False)
    
    def __repr__(self):
        return f"<BotConfig(bot_id={self.bot_id})>"


class BotFeature(Base):
    """Association table for bot-feature with extra config."""
    __tablename__ = 'bot_features_extended'
    
    bot_id = Column(Integer, ForeignKey('bots.id', ondelete='CASCADE'), primary_key=True)
    feature_id = Column(Integer, ForeignKey('features.id', ondelete='CASCADE'), primary_key=True)
    enabled = Column(Boolean, default=True)
    config = Column(Text, nullable=True)  # JSON specific to this bot's use of feature
    
    added_at = Column(DateTime(timezone=True), server_default=func.now())


# ============================================================================
# File Storage Model
# ============================================================================

class File(Base):
    """
    File metadata for uploaded files.
    
    This table tracks all uploaded files (profile photos, message attachments, etc.)
    for proper management, deduplication, and cleanup.
    
    The actual file content is stored on disk (see uploads_dir in config).
    This table stores metadata and the path to the file.
    """
    __tablename__ = 'files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # File identification
    original_filename = Column(String(255), nullable=False)  # What user uploaded
    stored_path = Column(String(500), nullable=False, unique=True)  # Path on disk
    
    # File metadata
    file_type = Column(Enum(FileType), nullable=False, default=FileType.OTHER)
    mime_type = Column(String(100), nullable=True)  # e.g., "image/jpeg"
    size_bytes = Column(Integer, nullable=True)     # File size in bytes
    
    # Ownership
    uploaded_by = Column(Integer, ForeignKey('users.id'), nullable=True)
    
    # Status
    is_deleted = Column(Boolean, default=False)  # Soft delete for cleanup
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    uploader = relationship("User", foreign_keys=[uploaded_by])
    
    __table_args__ = (
        Index('idx_files_type', 'file_type'),
        Index('idx_files_uploader', 'uploaded_by'),
        Index('idx_files_created', 'created_at'),
    )
    
    def __repr__(self):
        return f"<File(id={self.id}, type={self.file_type.value}, path='{self.stored_path}')>"
