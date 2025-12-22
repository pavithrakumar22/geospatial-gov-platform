"""
Dependencies module for FastAPI application.

This module contains reusable dependencies including:
- Role-based access control (RBAC)
- Authentication checks
- Authorization helpers
"""

from app.dependencies.roles import (
    require_admin,
    require_analyst,
    require_any_role,
    require_admin_or_analyst,
    get_current_user_with_permissions
)

__all__ = [
    "require_admin",
    "require_analyst",
    "require_any_role",
    "require_admin_or_analyst",
    "get_current_user_with_permissions"
]
