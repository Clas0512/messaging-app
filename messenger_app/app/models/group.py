"""
Group Domain Models.

Dataclasses representing group and membership entities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


@dataclass
class GroupRoleModel:
    """Role within a group."""
    id: Optional[int] = None
    group_id: int = 0
    name: str = ""
    description: Optional[str] = None
    can_manage_members: bool = False
    can_manage_messages: bool = False
    can_manage_bots: bool = False
    can_invite: bool = True


@dataclass
class GroupMemberModel:
    """Membership of a user in a group."""
    id: Optional[int] = None
    group_id: int = 0
    user_id: int = 0
    group_role_id: Optional[int] = None
    joined_at: Optional[datetime] = None
    is_active: bool = True
    
    # Populated fields
    username: Optional[str] = None
    nickname: Optional[str] = None
    special_id: Optional[str] = None
    role_name: Optional[str] = None


@dataclass
class GroupModel:
    """Group/Community representation."""
    id: Optional[int] = None
    name: str = ""
    description: Optional[str] = None
    avatar_path: Optional[str] = None
    is_private: bool = False
    invite_code: Optional[str] = None
    creator_id: int = 0
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    # Populated fields
    creator_name: Optional[str] = None
    member_count: int = 0
    members: List[GroupMemberModel] = field(default_factory=list)
