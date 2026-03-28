"""
User Service Module.

Business logic for user profile management, profile updates,
and user-related operations.
"""

from typing import Optional, List

from ..database import get_session, User, UserProfile
from ..models.user import UserModel, UserProfileModel


class UserService:
    """
    Service for user-related business operations.
    
    Provides methods for profile management, user lookup,
    and user data transformations.
    """
    
    @staticmethod
    def get_user_by_id(user_id: int) -> Optional[UserModel]:
        """
        Get a user by ID with profile.
        
        Args:
            user_id: User's ID.
        
        Returns:
            UserModel or None.
        """
        with get_session() as session:
            user = session.query(User).filter_by(id=user_id).first()
            if not user:
                return None
            
            return _user_to_model(user)
    
    @staticmethod
    def get_user_by_special_id(special_id: str) -> Optional[UserModel]:
        """
        Get a user by their special ID.
        
        Args:
            special_id: Special ID (e.g., "*12345").
        
        Returns:
            UserModel or None.
        """
        with get_session() as session:
            user = session.query(User).filter_by(special_id=special_id).first()
            if not user:
                return None
            
            return _user_to_model(user)
    
    @staticmethod
    def get_user_by_username(username: str) -> Optional[UserModel]:
        """
        Get a user by username.
        
        Args:
            username: Username.
        
        Returns:
            UserModel or None.
        """
        with get_session() as session:
            user = session.query(User).filter_by(username=username).first()
            if not user:
                return None
            
            return _user_to_model(user)
    
    @staticmethod
    def update_profile(
        user_id: int,
        nickname: Optional[str] = None,
        bio: Optional[str] = None,
        profile_photo_path: Optional[str] = None,
        show_email: Optional[bool] = None,
        show_online_status: Optional[bool] = None,
    ) -> Optional[UserModel]:
        """
        Update a user's profile.
        
        Args:
            user_id: User's ID.
            nickname: New nickname.
            bio: New bio.
            profile_photo_path: Path to new profile photo.
            show_email: Privacy setting for email.
            show_online_status: Privacy setting for online status.
        
        Returns:
            Updated UserModel or None.
        """
        with get_session() as session:
            profile = session.query(UserProfile).filter_by(user_id=user_id).first()
            if not profile:
                return None
            
            if nickname is not None:
                profile.nickname = nickname
            if bio is not None:
                profile.bio = bio
            if profile_photo_path is not None:
                profile.profile_photo_path = profile_photo_path
            if show_email is not None:
                profile.show_email = show_email
            if show_online_status is not None:
                profile.show_online_status = show_online_status
            
            session.commit()
            
            user = session.query(User).filter_by(id=user_id).first()
            return _user_to_model(user) if user else None
    
    @staticmethod
    def search_users(query: str, limit: int = 20) -> List[UserModel]:
        """
        Search users by username, nickname, or special_id.
        
        Args:
            query: Search query.
            limit: Maximum results.
        
        Returns:
            List of matching UserModels.
        """
        with get_session() as session:
            users = session.query(User).join(UserProfile).filter(
                (User.username.ilike(f"%{query}%")) |
                (User.special_id.ilike(f"%{query}%")) |
                (UserProfile.nickname.ilike(f"%{query}%"))
            ).limit(limit).all()
            
            return [_user_to_model(u) for u in users]
    
    @staticmethod
    def list_active_users(limit: int = 100, offset: int = 0) -> List[UserModel]:
        """
        List active users.
        
        Args:
            limit: Maximum results.
            offset: Pagination offset.
        
        Returns:
            List of UserModels.
        """
        with get_session() as session:
            users = session.query(User).filter_by(is_active=True).offset(offset).limit(limit).all()
            return [_user_to_model(u) for u in users]


def _user_to_model(user: User) -> UserModel:
    """Convert database User to UserModel."""
    profile_model = None
    if user.profile:
        profile_model = UserProfileModel(
            id=user.profile.id,
            user_id=user.profile.user_id,
            nickname=user.profile.nickname,
            bio=user.profile.bio,
            profile_photo_path=user.profile.profile_photo_path,
            show_email=user.profile.show_email,
            show_online_status=user.profile.show_online_status,
            created_at=user.profile.created_at,
            updated_at=user.profile.updated_at,
        )
    
    return UserModel(
        id=user.id,
        special_id=user.special_id,
        email=user.email,
        username=user.username,
        is_active=user.is_active,
        is_verified=user.is_verified,
        is_banned=user.is_banned,
        created_at=user.created_at,
        updated_at=user.updated_at,
        last_login=user.last_login,
        profile=profile_model,
        roles=[r.name for r in user.roles],
    )
