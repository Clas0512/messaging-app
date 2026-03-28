"""
Bot Domain Models.

Dataclasses representing bot entities and features.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List


class BotTypeEnum(str, Enum):
    """Types of bots."""
    AUTOMATION = "automation"
    MODERATION = "moderation"
    NOTIFICATION = "notification"
    CUSTOM = "custom"


@dataclass
class BotFeatureModel:
    """Feature that can be enabled for a bot."""
    id: Optional[int] = None
    name: str = ""
    description: Optional[str] = None
    feature_type: str = ""
    default_config: Optional[str] = None  # JSON
    is_active: bool = True
    
    # Bot-specific state (when associated with a bot)
    enabled: bool = True
    config: Optional[str] = None  # JSON


@dataclass
class BotModel:
    """Bot entity representation."""
    id: Optional[int] = None
    name: str = ""
    description: Optional[str] = None
    avatar_path: Optional[str] = None
    bot_type: BotTypeEnum = BotTypeEnum.CUSTOM
    group_id: int = 0
    owner_id: int = 0
    is_active: bool = True
    is_public: bool = False
    config: Optional[str] = None  # JSON
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    # Populated fields
    owner_name: Optional[str] = None
    group_name: Optional[str] = None
    features: List[BotFeatureModel] = field(default_factory=list)
    
    # Detailed config (from BotConfig table)
    command_prefix: str = "!"
    respond_to_mentions: bool = True
    respond_to_commands: bool = True
    log_actions: bool = True
