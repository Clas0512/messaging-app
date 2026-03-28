"""
User Domain Models.

Dataclasses representing user and profile entities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List


@dataclass
class UserProfileModel:
    """User profile information."""
    id: Optional[int] = None
    user_id: int = 0
    nickname: str = ""
    bio: Optional[str] = None
    profile_photo_path: Optional[str] = None
    show_email: bool = False
    show_online_status: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


@dataclass
class UserModel:
    """User account representation."""
    id: Optional[int] = None
    special_id: str = ""
    email: str = ""
    username: str = ""
    is_active: bool = True
    is_verified: bool = False
    is_banned: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    # Related data (populated when needed)
    profile: Optional[UserProfileModel] = None
    roles: List[str] = field(default_factory=list)
    permissions: List[str] = field(default_factory=list)
    
    @property
    def display_name(self) -> str:
        """Get the display name (nickname or username)."""
        if self.profile and self.profile.nickname:
            return self.profile.nickname
        return self.username
    
    @property
    def full_identifier(self) -> str:
        """Get full identifier including special ID."""
        return f"{self.display_name} ({self.special_id})"
