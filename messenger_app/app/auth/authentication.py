"""
Authentication Module.

Provides user authentication functionality including:
- User registration with special ID generation
- Password hashing and verification
- Login/logout with JWT tokens
- Session management
"""

import secrets
import string
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

import bcrypt
import jwt

from ..config import get_config
from ..database import get_session, User, UserProfile, Role


@dataclass
class AuthResult:
    """Result of an authentication operation."""
    success: bool
    message: str
    user: Optional[User] = None
    token: Optional[str] = None


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password.
    
    Returns:
        str: Hashed password.
    """
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verify a password against its hash.
    
    Args:
        password: Plain text password.
        password_hash: Stored password hash.
    
    Returns:
        bool: True if password matches.
    """
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))


def generate_special_id() -> str:
    """
    Generate a unique special ID for a user.
    
    Format: * followed by digits (e.g., "*12345")
    
    Returns:
        str: Generated special ID.
    """
    config = get_config()
    while True:
        # Generate random digits
        digits = ''.join(secrets.choice(string.digits) for _ in range(config.auth.special_id_length))
        special_id = f"{config.auth.special_id_prefix}{digits}"
        
        # Check uniqueness
        with get_session() as session:
            existing = session.query(User).filter_by(special_id=special_id).first()
            if not existing:
                return special_id


def generate_token(user_id: int, expires_in_hours: Optional[int] = None) -> str:
    """
    Generate a JWT token for a user.
    
    Args:
        user_id: User's ID.
        expires_in_hours: Token expiry time in hours (default from config).
    
    Returns:
        str: JWT token.
    """
    config = get_config()
    expiry_hours = expires_in_hours or config.auth.token_expiry_hours
    
    payload = {
        'user_id': user_id,
        'iat': datetime.now(timezone.utc),
        'exp': datetime.now(timezone.utc) + timedelta(hours=expiry_hours),
    }
    
    return jwt.encode(payload, config.auth.secret_key, algorithm='HS256')


def verify_token(token: str) -> Optional[dict]:
    """
    Verify and decode a JWT token.
    
    Args:
        token: JWT token string.
    
    Returns:
        dict: Decoded payload if valid, None otherwise.
    """
    config = get_config()
    
    try:
        payload = jwt.decode(token, config.auth.secret_key, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


class AuthenticationService:
    """
    Service class for authentication operations.
    
    Provides high-level methods for user registration, login,
    and account management.
    """
    
    @staticmethod
    def register(
        email: str,
        username: str,
        password: str,
        nickname: str,
        special_id: Optional[str] = None,
    ) -> AuthResult:
        """
        Register a new user.
        
        Args:
            email: User's email address.
            username: Unique username.
            password: Plain text password.
            nickname: Display name.
            special_id: Optional custom special ID (auto-generated if None).
        
        Returns:
            AuthResult: Registration result.
        """
        config = get_config()
        
        # Validate password length
        if len(password) < config.auth.password_min_length:
            return AuthResult(
                success=False,
                message=f"Password must be at least {config.auth.password_min_length} characters."
            )
        
        with get_session() as session:
            # Check for existing email/username
            if session.query(User).filter_by(email=email).first():
                return AuthResult(success=False, message="Email already registered.")
            
            if session.query(User).filter_by(username=username).first():
                return AuthResult(success=False, message="Username already taken.")
            
            # Generate or validate special_id
            if special_id is None:
                special_id = generate_special_id()
            else:
                if not special_id.startswith(config.auth.special_id_prefix):
                    special_id = f"{config.auth.special_id_prefix}{special_id.lstrip(config.auth.special_id_prefix)}"
                
                if session.query(User).filter_by(special_id=special_id).first():
                    return AuthResult(success=False, message="Special ID already taken.")
            
            # Create user
            user = User(
                special_id=special_id,
                email=email,
                username=username,
                password_hash=hash_password(password),
                is_active=True,
                is_verified=False,
            )
            session.add(user)
            session.flush()
            
            # Create profile
            profile = UserProfile(
                user_id=user.id,
                nickname=nickname,
            )
            session.add(profile)
            
            # Assign default 'user' role
            default_role = session.query(Role).filter_by(name='user').first()
            if default_role:
                user.roles.append(default_role)
            
            session.commit()
            
            # Generate token
            token = generate_token(user.id)
            
            return AuthResult(
                success=True,
                message="Registration successful.",
                user=user,
                token=token,
            )
    
    @staticmethod
    def login(identifier: str, password: str) -> AuthResult:
        """
        Authenticate a user.
        
        Args:
            identifier: Email, username, or special_id.
            password: Plain text password.
        
        Returns:
            AuthResult: Login result with token if successful.
        """
        with get_session() as session:
            # Find user by email, username, or special_id
            user = session.query(User).filter(
                (User.email == identifier) |
                (User.username == identifier) |
                (User.special_id == identifier)
            ).first()
            
            if not user:
                return AuthResult(success=False, message="User not found.")
            
            if not user.is_active:
                return AuthResult(success=False, message="Account is deactivated.")
            
            if user.is_banned:
                return AuthResult(success=False, message="Account is banned.")
            
            if not verify_password(password, user.password_hash):
                return AuthResult(success=False, message="Invalid password.")
            
            # Update last login
            user.last_login = datetime.now(timezone.utc)
            session.commit()
            
            # Generate token
            token = generate_token(user.id)
            
            return AuthResult(
                success=True,
                message="Login successful.",
                user=user,
                token=token,
            )
    
    @staticmethod
    def get_user_from_token(token: str) -> Optional[User]:
        """
        Get user from JWT token.
        
        Args:
            token: JWT token.
        
        Returns:
            User: User object if valid, None otherwise.
        """
        payload = verify_token(token)
        if not payload:
            return None
        
        user_id = payload.get('user_id')
        if not user_id:
            return None
        
        with get_session() as session:
            return session.query(User).filter_by(id=user_id).first()
    
    @staticmethod
    def change_password(user_id: int, old_password: str, new_password: str) -> AuthResult:
        """
        Change a user's password.
        
        Args:
            user_id: User's ID.
            old_password: Current password.
            new_password: New password.
        
        Returns:
            AuthResult: Result of password change.
        """
        config = get_config()
        
        if len(new_password) < config.auth.password_min_length:
            return AuthResult(
                success=False,
                message=f"Password must be at least {config.auth.password_min_length} characters."
            )
        
        with get_session() as session:
            user = session.query(User).filter_by(id=user_id).first()
            
            if not user:
                return AuthResult(success=False, message="User not found.")
            
            if not verify_password(old_password, user.password_hash):
                return AuthResult(success=False, message="Current password is incorrect.")
            
            user.password_hash = hash_password(new_password)
            session.commit()
            
            return AuthResult(success=True, message="Password changed successfully.")
    
    @staticmethod
    def deactivate_account(user_id: int) -> AuthResult:
        """
        Deactivate a user account.
        
        Args:
            user_id: User's ID.
        
        Returns:
            AuthResult: Result of deactivation.
        """
        with get_session() as session:
            user = session.query(User).filter_by(id=user_id).first()
            
            if not user:
                return AuthResult(success=False, message="User not found.")
            
            user.is_active = False
            session.commit()
            
            return AuthResult(success=True, message="Account deactivated.")
    
    @staticmethod
    def validate_special_id(special_id: str) -> bool:
        """
        Validate special ID format.
        
        Args:
            special_id: Special ID to validate.
        
        Returns:
            bool: True if valid format.
        """
        config = get_config()
        
        if not special_id.startswith(config.auth.special_id_prefix):
            return False
        
        digits = special_id[len(config.auth.special_id_prefix):]
        
        if len(digits) != config.auth.special_id_length:
            return False
        
        return digits.isdigit()
