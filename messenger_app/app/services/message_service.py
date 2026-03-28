"""
Message Service Module.

Business logic for direct and group messaging.
"""

from datetime import datetime, timezone
from typing import Optional, List

from ..database import (
    get_session,
    User,
    DirectMessage,
    GroupMessage,
    Group,
    GroupMember,
)
from ..models.message import (
    MessageTypeEnum,
    DirectMessageModel,
    GroupMessageModel,
)


class MessageService:
    """
    Service for messaging operations.
    
    Provides methods for sending, receiving, and managing
    direct messages and group messages.
    """
    
    # =========================================================================
    # Direct Messages
    # =========================================================================
    
    @staticmethod
    def send_direct_message(
        sender_id: int,
        receiver_id: int,
        content: str,
        message_type: MessageTypeEnum = MessageTypeEnum.TEXT,
        attachment_path: Optional[str] = None,
    ) -> Optional[DirectMessageModel]:
        """
        Send a direct message.
        
        Args:
            sender_id: Sender's user ID.
            receiver_id: Receiver's user ID.
            content: Message content.
            message_type: Type of message.
            attachment_path: Path to attachment if any.
        
        Returns:
            DirectMessageModel or None.
        """
        with get_session() as session:
            # Verify receiver exists
            receiver = session.query(User).filter_by(id=receiver_id).first()
            if not receiver:
                return None
            
            dm = DirectMessage(
                sender_id=sender_id,
                receiver_id=receiver_id,
                content=content,
                message_type=message_type.value,
                attachment_path=attachment_path,
            )
            session.add(dm)
            session.commit()
            
            return _dm_to_model(dm)
    
    @staticmethod
    def get_direct_messages(
        user1_id: int,
        user2_id: int,
        limit: int = 50,
        offset: int = 0,
    ) -> List[DirectMessageModel]:
        """
        Get conversation between two users.
        
        Args:
            user1_id: First user ID.
            user2_id: Second user ID.
            limit: Maximum messages.
            offset: Pagination offset.
        
        Returns:
            List of DirectMessageModel.
        """
        with get_session() as session:
            messages = session.query(DirectMessage).filter(
                ((DirectMessage.sender_id == user1_id) & (DirectMessage.receiver_id == user2_id)) |
                ((DirectMessage.sender_id == user2_id) & (DirectMessage.receiver_id == user1_id))
            ).filter_by(is_deleted=False).order_by(DirectMessage.created_at.desc()).offset(offset).limit(limit).all()
            
            return [_dm_to_model(m) for m in reversed(messages)]
    
    @staticmethod
    def mark_direct_message_read(message_id: int, user_id: int) -> bool:
        """
        Mark a direct message as read.
        
        Args:
            message_id: Message ID.
            user_id: User marking as read (must be receiver).
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            dm = session.query(DirectMessage).filter_by(id=message_id, receiver_id=user_id).first()
            if not dm:
                return False
            
            dm.is_read = True
            dm.read_at = datetime.now(timezone.utc)
            session.commit()
            return True
    
    @staticmethod
    def delete_direct_message(message_id: int, user_id: int) -> bool:
        """
        Soft delete a direct message (only by sender).
        
        Args:
            message_id: Message ID.
            user_id: User requesting deletion (must be sender).
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            dm = session.query(DirectMessage).filter_by(id=message_id, sender_id=user_id).first()
            if not dm:
                return False
            
            dm.is_deleted = True
            session.commit()
            return True
    
    # =========================================================================
    # Group Messages
    # =========================================================================
    
    @staticmethod
    def send_group_message(
        sender_id: int,
        group_id: int,
        content: str,
        message_type: MessageTypeEnum = MessageTypeEnum.TEXT,
        attachment_path: Optional[str] = None,
        reply_to_id: Optional[int] = None,
    ) -> Optional[GroupMessageModel]:
        """
        Send a message to a group.
        
        Args:
            sender_id: Sender's user ID.
            group_id: Group ID.
            content: Message content.
            message_type: Type of message.
            attachment_path: Path to attachment.
            reply_to_id: ID of message being replied to.
        
        Returns:
            GroupMessageModel or None.
        """
        with get_session() as session:
            # Verify user is member of group
            membership = session.query(GroupMember).filter_by(
                group_id=group_id,
                user_id=sender_id,
                is_active=True,
            ).first()
            if not membership:
                return None
            
            gm = GroupMessage(
                group_id=group_id,
                sender_id=sender_id,
                content=content,
                message_type=message_type.value,
                attachment_path=attachment_path,
                reply_to_id=reply_to_id,
            )
            session.add(gm)
            session.commit()
            
            return _gm_to_model(gm)
    
    @staticmethod
    def get_group_messages(
        group_id: int,
        limit: int = 50,
        offset: int = 0,
    ) -> List[GroupMessageModel]:
        """
        Get messages in a group.
        
        Args:
            group_id: Group ID.
            limit: Maximum messages.
            offset: Pagination offset.
        
        Returns:
            List of GroupMessageModel.
        """
        with get_session() as session:
            messages = session.query(GroupMessage).filter_by(
                group_id=group_id,
                is_deleted=False,
            ).order_by(GroupMessage.created_at.desc()).offset(offset).limit(limit).all()
            
            return [_gm_to_model(m) for m in reversed(messages)]
    
    @staticmethod
    def delete_group_message(message_id: int, user_id: int) -> bool:
        """
        Soft delete a group message (by sender or moderator).
        
        Args:
            message_id: Message ID.
            user_id: User requesting deletion.
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            gm = session.query(GroupMessage).filter_by(id=message_id).first()
            if not gm:
                return False
            
            # Check if sender or group admin
            if gm.sender_id == user_id:
                gm.is_deleted = True
                session.commit()
                return True
            
            # Check for moderation permission
            from ..auth.authorization import is_group_admin
            user = session.query(User).filter_by(id=user_id).first()
            if user and is_group_admin(user, gm.group_id):
                gm.is_deleted = True
                session.commit()
                return True
            
            return False


def _dm_to_model(dm: DirectMessage) -> DirectMessageModel:
    """Convert DirectMessage to DirectMessageModel."""
    sender_name = dm.sender.profile.nickname if dm.sender and dm.sender.profile else dm.sender.username if dm.sender else None
    receiver_name = dm.receiver.profile.nickname if dm.receiver and dm.receiver.profile else dm.receiver.username if dm.receiver else None
    
    return DirectMessageModel(
        id=dm.id,
        sender_id=dm.sender_id,
        receiver_id=dm.receiver_id,
        content=dm.content,
        message_type=MessageTypeEnum(dm.message_type.value),
        attachment_path=dm.attachment_path,
        is_deleted=dm.is_deleted,
        is_edited=dm.is_edited,
        created_at=dm.created_at,
        edited_at=dm.edited_at,
        is_read=dm.is_read,
        read_at=dm.read_at,
        sender_name=sender_name,
        receiver_name=receiver_name,
    )


def _gm_to_model(gm: GroupMessage) -> GroupMessageModel:
    """Convert GroupMessage to GroupMessageModel."""
    sender_name = gm.sender.profile.nickname if gm.sender and gm.sender.profile else gm.sender.username if gm.sender else None
    
    return GroupMessageModel(
        id=gm.id,
        sender_id=gm.sender_id,
        group_id=gm.group_id,
        content=gm.content,
        message_type=MessageTypeEnum(gm.message_type.value),
        attachment_path=gm.attachment_path,
        is_deleted=gm.is_deleted,
        is_edited=gm.is_edited,
        created_at=gm.created_at,
        edited_at=gm.edited_at,
        reply_to_id=gm.reply_to_id,
        sender_name=sender_name,
    )
