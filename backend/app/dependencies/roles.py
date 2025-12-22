"""
Role-Based Access Control (RBAC) Dependencies

This module provides reusable FastAPI dependencies for enforcing
role-based access control across all protected endpoints.

Usage:
    @router.post("/regions", dependencies=[Depends(require_admin)])
    def create_region(...):
        ...
    
    @router.get("/regions")
    def list_regions(user: User = Depends(require_any_role(["ADMIN", "ANALYST"]))):
        ...
"""

from typing import List, Callable
from fastapi import Depends, HTTPException, status
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import UserRole


def require_admin() -> Callable:
    """
    Dependency that requires ADMIN role.
    
    Returns:
        Dependency function that validates admin access
        
    Raises:
        HTTPException 403: If user is not an ADMIN
        
    Usage:
        @router.post("/regions", dependencies=[Depends(require_admin)])
        async def create_region(...):
            ...
    """
    async def admin_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != UserRole.ADMIN.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return admin_checker


def require_analyst() -> Callable:
    """
    Dependency that requires ANALYST role.
    
    Returns:
        Dependency function that validates analyst access
        
    Raises:
        HTTPException 403: If user is not an ANALYST
        
    Usage:
        @router.get("/analysis", dependencies=[Depends(require_analyst)])
        async def get_analysis(...):
            ...
    """
    async def analyst_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role != UserRole.ANALYST.value:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return analyst_checker


def require_any_role(allowed_roles: List[str]) -> Callable:
    """
    Dependency that requires user to have ANY of the specified roles.
    
    Args:
        allowed_roles: List of role names (e.g., ["ADMIN", "ANALYST"])
        
    Returns:
        Dependency function that validates role access
        
    Raises:
        HTTPException 403: If user's role is not in allowed_roles
        
    Usage:
        @router.get("/regions")
        async def list_regions(
            user: User = Depends(require_any_role(["ADMIN", "ANALYST", "VIEWER"]))
        ):
            ...
    """
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions"
            )
        return current_user
    return role_checker


def require_admin_or_analyst() -> Callable:
    """
    Convenience dependency for ADMIN or ANALYST roles.
    Equivalent to require_any_role(["ADMIN", "ANALYST"])
    
    Returns:
        Dependency function that validates admin or analyst access
        
    Raises:
        HTTPException 403: If user is neither ADMIN nor ANALYST
        
    Usage:
        @router.post("/analysis/run", dependencies=[Depends(require_admin_or_analyst)])
        async def run_analysis(...):
            ...
    """
    return require_any_role([UserRole.ADMIN.value, UserRole.ANALYST.value])


# Pre-configured dependencies for common use cases
def get_current_user_with_permissions(
    current_user: User = Depends(get_current_user)
) -> User:
    """
    Get current authenticated user (any role).
    
    This is a pass-through dependency that can be used when you need
    the user object but don't require specific role checking.
    
    Returns:
        Current authenticated user
        
    Usage:
        @router.get("/profile")
        async def get_profile(user: User = Depends(get_current_user_with_permissions)):
            return user
    """
    return current_user
