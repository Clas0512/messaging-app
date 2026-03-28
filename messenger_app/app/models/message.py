"""
Message Domain Models.

Dataclasses representing message entities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class MessageTypeEnum(str, Enum):
    """Types of messages."""
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"
    SYSTEM = "system"


@dataclass
class MessageModel:
    """Base message representation."""
    id: Optional[int] = None
    sender_id: int = 0
    content: str = ""
    message_type: MessageTypeEnum = MessageTypeEnum.TEXT
    attachment_path: Optional[str] = None
    is_deleted: bool = False
    is_edited: bool = False
    created_at: Optional[datetime] = None
    edited_at: Optional[datetime] = None
    
    sender_name: Optional[str] = None  # Populated for display


@dataclass
class DirectMessageModel(MessageModel):
    """Direct message between two users."""
    receiver_id: int = 0
    is_read: bool = False
    read_at: Optional[datetime] = None
    
    receiver_name: Optional[str] = None  # Populated for display


@dataclass
class GroupMessageModel(MessageModel):
    """Message in a group."""
    group_id: int = 0
    reply_to_id: Optional[int] = None
    reply_to_content: Optional[str] = None  # Populated for display
