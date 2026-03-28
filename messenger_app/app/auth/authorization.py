"""
Authorization Module.

Provides role-based access control (RBAC) functionality including:
- Permission checking
- Role verification
- Resource access control
- Decorators for access control
"""

from functools import wraps
from typing import Callable, List, Optional, Union

from ..database import get_session, User, Role, Permission


class AuthorizationService:
    """
    Service class for authorization operations.
    
    Provides methods to check permissions, roles, and access control.
    """
    
    @staticmethod
    def has_permission(user: User, permission_name: str) -> bool:
        """
        Check if a user has a specific permission.
        
        Args:
            user: User object (must have roles loaded).
            permission_name: Name of the permission (e.g., 'group:create').
        
        Returns:
            bool: True if user has the permission.
        """
        for role in user.roles:
            for permission in role.permissions:
                if permission.name == permission_name:
                    return True
        return False
    
    @staticmethod
    def has_role(user: User, role_name: str) -> bool:
        """
        Check if a user has a specific role.
        
        Args:
            user: User object (must have roles loaded).
            role_name: Name of the role (e.g., 'admin').
        
        Returns:
            bool: True if user has the role.
        """
        for role in user.roles:
            if role.name == role_name:
                return True
        return False
    
    @staticmethod
    def get_user_permissions(user: User) -> List[str]:
        """
        Get all permissions for a user.
        
        Args:
            user: User object (must have roles loaded).
        
        Returns:
            List[str]: List of permission names.
        """
        permissions = set()
        for role in user.roles:
            for permission in role.permissions:
                permissions.add(permission.name)
        return list(permissions)
    
    @staticmethod
    def get_user_roles(user: User) -> List[str]:
        """
        Get all role names for a user.
        
        Args:
            user: User object (must have roles loaded).
        
        Returns:
            List[str]: List of role names.
        """
        return [role.name for role in user.roles]
    
    @staticmethod
    def can_access_resource(
        user: User,
        resource: str,
        action: str,
        resource_owner_id: Optional[int] = None,
    ) -> bool:
        """
        Check if user can access a resource with a specific action.
        
        Args:
            user: User object.
            resource: Resource name (e.g., 'group', 'message').
            action: Action name (e.g., 'create', 'update').
            resource_owner_id: ID of the resource owner (for ownership checks).
        
        Returns:
            bool: True if access is allowed.
        """
        # Admins can do everything
        if AuthorizationService.has_role(user, 'admin'):
            return True
        
        # Check specific permission
        permission_name = f"{resource}:{action}"
        if AuthorizationService.has_permission(user, permission_name):
            return True
        
        # Ownership check for update/delete actions
        if resource_owner_id is not None and user.id == resource_owner_id:
            # Allow update/delete on own resources if user has basic permission
            own_permission = f"{resource}:update_own" if action == 'update' else f"{resource}:delete_own"
            # Also allow if they have the general permission (already checked above)
            # For now, allow owner to update/delete their own content
            return action in ('update', 'delete')
        
        return False


# Convenience functions

def has_permission(user: User, permission_name: str) -> bool:
    """Check if user has a permission."""
    return AuthorizationService.has_permission(user, permission_name)


def has_role(user: User, role_name: str) -> bool:
    """Check if user has a role."""
    return AuthorizationService.has_role(user, role_name)


def can_access_resource(
    user: User,
    resource: str,
    action: str,
    resource_owner_id: Optional[int] = None,
) -> bool:
    """Check if user can access a resource."""
    return AuthorizationService.can_access_resource(user, resource, action, resource_owner_id)


def require_permission(permission_name: str) -> Callable:
    """
    Decorator to require a specific permission.
    
    Usage:
        @require_permission('group:create')
        def create_group(user, ...):
            ...
    
    Raises:
        PermissionError: If user lacks the permission.
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(user: User, *args, **kwargs):
            if not has_permission(user, permission_name):
                raise PermissionError(
                    f"User {user.username} lacks permission: {permission_name}"
                )
            return func(user, *args, **kwargs)
        return wrapper
    return decorator


def require_role(role_name: str) -> Callable:
    """
    Decorator to require a specific role.
    
    Usage:
        @require_role('admin')
        def admin_only_action(user, ...):
            ...
    
    Raises:
        PermissionError: If user lacks the role.
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(user: User, *args, **kwargs):
            if not has_role(user, role_name):
                raise PermissionError(
                    f"User {user.username} lacks role: {role_name}"
                )
            return func(user, *args, **kwargs)
        return wrapper
    return decorator


def require_any_role(role_names: List[str]) -> Callable:
    """
    Decorator to require any of the specified roles.
    
    Usage:
        @require_any_role(['admin', 'moderator'])
        def mod_action(user, ...):
            ...
    
    Raises:
        PermissionError: If user lacks all specified roles.
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(user: User, *args, **kwargs):
            for role_name in role_names:
                if has_role(user, role_name):
                    return func(user, *args, **kwargs)
            raise PermissionError(
                f"User {user.username} lacks any required role: {role_names}"
            )
        return wrapper
    return decorator


# Group-level authorization helpers

def is_group_admin(user: User, group_id: int) -> bool:
    """
    Check if user is an admin of a specific group.
    
    Args:
        user: User object (must have group_memberships loaded).
        group_id: Group ID to check.
    
    Returns:
        bool: True if user is group admin.
    """
    from ..database import GroupMember, GroupRole
    
    for membership in user.group_memberships:
        if membership.group_id == group_id and membership.group_role:
            if membership.group_role.name == 'admin':
                return True
    return False


def is_group_member(user: User, group_id: int) -> bool:
    """
    Check if user is a member of a specific group.
    
    Args:
        user: User object.
        group_id: Group ID to check.
    
    Returns:
        bool: True if user is a group member.
    """
    for membership in user.group_memberships:
        if membership.group_id == group_id and membership.is_active:
            return True
    return False


def can_manage_group(user: User, group_id: int) -> bool:
    """
    Check if user can manage a group (admin or creator).
    
    Args:
        user: User object.
        group_id: Group ID.
    
    Returns:
        bool: True if user can manage the group.
    """
    # Check if creator
    from ..database import Group
    
    with get_session() as session:
        group = session.query(Group).filter_by(id=group_id).first()
        if group and group.creator_id == user.id:
            return True
    
    return is_group_admin(user, group_id)


def get_group_role(user: User, group_id: int) -> Optional[str]:
    """
    Get user's role in a group.
    
    Args:
        user: User object.
        group_id: Group ID.
    
    Returns:
        Optional[str]: Role name or None.
    """
    for membership in user.group_memberships:
        if membership.group_id == group_id and membership.is_active:
            if membership.group_role:
                return membership.group_role.name
    return None
