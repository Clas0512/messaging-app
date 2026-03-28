"""
Authentication and Authorization Package.

Provides user authentication (login, register, session management)
and authorization (roles, permissions, access control).
"""

from .authentication import (
    AuthenticationService,
    hash_password,
    verify_password,
    generate_special_id,
    generate_token,
    verify_token,
    AuthResult,
)
from .authorization import (
    AuthorizationService,
    has_permission,
    has_role,
    can_access_resource,
    require_permission,
)

__all__ = [
    # Authentication
    'AuthenticationService',
    'hash_password',
    'verify_password',
    'generate_special_id',
    'generate_token',
    'verify_token',
    'AuthResult',
    # Authorization
    'AuthorizationService',
    'has_permission',
    'has_role',
    'can_access_resource',
    'require_permission',
]
