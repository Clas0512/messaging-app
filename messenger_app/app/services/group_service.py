"""
Group Service Module.

Business logic for group/community management.
"""

from typing import Optional, List

from ..database import (
    get_session,
    Group,
    GroupMember,
    GroupRole,
    User,
)
from ..models.group import GroupModel, GroupMemberModel, GroupRoleModel


class GroupService:
    """
    Service for group-related operations.
    
    Provides methods for creating, managing, and interacting
    with groups/communities.
    """
    
    @staticmethod
    def create_group(
        creator_id: int,
        name: str,
        description: Optional[str] = None,
        is_private: bool = False,
    ) -> Optional[GroupModel]:
        """
        Create a new group.
        
        Args:
            creator_id: Creator's user ID.
            name: Group name.
            description: Group description.
            is_private: Whether group is private.
        
        Returns:
            GroupModel or None.
        """
        with get_session() as session:
            group = Group(
                name=name,
                description=description,
                is_private=is_private,
                creator_id=creator_id,
            )
            session.add(group)
            session.flush()
            
            # Create default admin role
            admin_role = GroupRole(
                group_id=group.id,
                name='admin',
                description='Group administrator',
                can_manage_members=True,
                can_manage_messages=True,
                can_manage_bots=True,
                can_invite=True,
            )
            session.add(admin_role)
            session.flush()
            
            # Create member role
            member_role = GroupRole(
                group_id=group.id,
                name='member',
                description='Group member',
                can_manage_members=False,
                can_manage_messages=False,
                can_manage_bots=False,
                can_invite=True,
            )
            session.add(member_role)
            session.flush()
            
            # Add creator as admin
            membership = GroupMember(
                group_id=group.id,
                user_id=creator_id,
                group_role_id=admin_role.id,
            )
            session.add(membership)
            session.commit()
            
            return _group_to_model(group)
    
    @staticmethod
    def get_group(group_id: int) -> Optional[GroupModel]:
        """
        Get a group by ID.
        
        Args:
            group_id: Group ID.
        
        Returns:
            GroupModel or None.
        """
        with get_session() as session:
            group = session.query(Group).filter_by(id=group_id).first()
            if not group:
                return None
            
            return _group_to_model(group)
    
    @staticmethod
    def get_group_by_invite_code(invite_code: str) -> Optional[GroupModel]:
        """
        Get a group by invite code.
        
        Args:
            invite_code: Invite code.
        
        Returns:
            GroupModel or None.
        """
        with get_session() as session:
            group = session.query(Group).filter_by(invite_code=invite_code).first()
            if not group:
                return None
            
            return _group_to_model(group)
    
    @staticmethod
    def update_group(
        group_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        avatar_path: Optional[str] = None,
    ) -> Optional[GroupModel]:
        """
        Update group details.
        
        Args:
            group_id: Group ID.
            name: New name.
            description: New description.
            avatar_path: New avatar path.
        
        Returns:
            Updated GroupModel or None.
        """
        with get_session() as session:
            group = session.query(Group).filter_by(id=group_id).first()
            if not group:
                return None
            
            if name is not None:
                group.name = name
            if description is not None:
                group.description = description
            if avatar_path is not None:
                group.avatar_path = avatar_path
            
            session.commit()
            return _group_to_model(group)
    
    @staticmethod
    def add_member(
        group_id: int,
        user_id: int,
        role_name: str = 'member',
    ) -> bool:
        """
        Add a user to a group.
        
        Args:
            group_id: Group ID.
            user_id: User ID to add.
            role_name: Role to assign (default: member).
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            # Check if already member
            existing = session.query(GroupMember).filter_by(
                group_id=group_id,
                user_id=user_id,
            ).first()
            if existing:
                return False
            
            # Get role
            role = session.query(GroupRole).filter_by(
                group_id=group_id,
                name=role_name,
            ).first()
            
            membership = GroupMember(
                group_id=group_id,
                user_id=user_id,
                group_role_id=role.id if role else None,
            )
            session.add(membership)
            session.commit()
            return True
    
    @staticmethod
    def remove_member(group_id: int, user_id: int) -> bool:
        """
        Remove a user from a group.
        
        Args:
            group_id: Group ID.
            user_id: User ID to remove.
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            membership = session.query(GroupMember).filter_by(
                group_id=group_id,
                user_id=user_id,
            ).first()
            if not membership:
                return False
            
            session.delete(membership)
            session.commit()
            return True
    
    @staticmethod
    def get_group_members(group_id: int) -> List[GroupMemberModel]:
        """
        Get all members of a group.
        
        Args:
            group_id: Group ID.
        
        Returns:
            List of GroupMemberModel.
        """
        with get_session() as session:
            members = session.query(GroupMember).filter_by(
                group_id=group_id,
                is_active=True,
            ).all()
            
            return [_member_to_model(m) for m in members]
    
    @staticmethod
    def list_user_groups(user_id: int) -> List[GroupModel]:
        """
        List all groups a user is a member of.
        
        Args:
            user_id: User ID.
        
        Returns:
            List of GroupModel.
        """
        with get_session() as session:
            memberships = session.query(GroupMember).filter_by(
                user_id=user_id,
                is_active=True,
            ).all()
            
            groups = []
            for m in memberships:
                group = session.query(Group).filter_by(id=m.group_id).first()
                if group:
                    groups.append(_group_to_model(group))
            
            return groups


def _group_to_model(group: Group) -> GroupModel:
    """Convert database Group to GroupModel."""
    creator_name = None
    if group.creator:
        creator_name = group.creator.profile.nickname if group.creator.profile else group.creator.username
    
    return GroupModel(
        id=group.id,
        name=group.name,
        description=group.description,
        avatar_path=group.avatar_path,
        is_private=group.is_private,
        invite_code=group.invite_code,
        creator_id=group.creator_id,
        is_active=group.is_active,
        created_at=group.created_at,
        updated_at=group.updated_at,
        creator_name=creator_name,
        member_count=len(group.members),
    )


def _member_to_model(membership: GroupMember) -> GroupMemberModel:
    """Convert GroupMember to GroupMemberModel."""
    username = membership.user.username if membership.user else None
    nickname = membership.user.profile.nickname if membership.user and membership.user.profile else None
    special_id = membership.user.special_id if membership.user else None
    role_name = membership.group_role.name if membership.group_role else None
    
    return GroupMemberModel(
        id=membership.id,
        group_id=membership.group_id,
        user_id=membership.user_id,
        group_role_id=membership.group_role_id,
        joined_at=membership.joined_at,
        is_active=membership.is_active,
        username=username,
        nickname=nickname,
        special_id=special_id,
        role_name=role_name,
    )
