"""
Domain Models Package.

Contains Python dataclasses and domain objects that represent
business entities (separate from database models).
"""

from .user import UserModel, UserProfileModel
from .message import MessageModel, DirectMessageModel, GroupMessageModel
from .group import GroupModel, GroupMemberModel
from .bot import BotModel, BotFeatureModel

__all__ = [
    'UserModel',
    'UserProfileModel',
    'MessageModel',
    'DirectMessageModel',
    'GroupMessageModel',
    'GroupModel',
    'GroupMemberModel',
    'BotModel',
    'BotFeatureModel',
]
