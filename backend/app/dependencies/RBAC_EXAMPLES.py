"""
Quick Reference: RBAC Usage Examples

Copy-paste these examples when implementing new protected endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.roles import require_admin, require_any_role
from app.models.user import User


router = APIRouter(prefix="/api/example", tags=["example"])


# ============================================================================
# PATTERN 1: ADMIN-ONLY OPERATION (CREATE, DELETE, MODIFY)
# ============================================================================

@router.post("/resource")
async def create_resource(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin())
):
    """Only ADMIN can create resources."""
    # Only ADMIN role reaches here
    # current_user object is available
    return {"message": f"Created by {current_user.name}"}


# ============================================================================
# PATTERN 2: MULTI-ROLE OPERATION (READ-ONLY)
# ============================================================================

@router.get("/resource")
async def list_resources(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role(["ADMIN", "ANALYST", "VIEWER"]))
):
    """All authenticated users can view resources."""
    # All roles reach here
    # current_user object is available
    return {"user": current_user.name, "role": current_user.role}


# ============================================================================
# PATTERN 3: USING DEPENDENCIES PARAMETER (NO USER INJECTION)
# ============================================================================

@router.delete("/resource/{id}", dependencies=[Depends(require_admin())])
async def delete_resource(resource_id: int, db: Session = Depends(get_db)):
    """
    Only ADMIN can delete.
    User object is validated but not injected into function parameters.
    """
    # User is checked but not available in function
    # Use this when you don't need the user object
    return {"deleted": resource_id}


# ============================================================================
# PATTERN 4: ADMIN OR ANALYST (COMMON COMBINATION)
# ============================================================================

from app.dependencies.roles import require_admin_or_analyst

@router.post("/analysis")
async def run_analysis(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_analyst())
):
    """ADMIN or ANALYST can run analysis. VIEWER cannot."""
    # ADMIN or ANALYST only
    return {"analysis": "running", "by": current_user.role}


# ============================================================================
# PATTERN 5: CONDITIONAL LOGIC BASED ON ROLE
# ============================================================================

@router.get("/resource/{id}")
async def get_resource(
    resource_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_any_role(["ADMIN", "ANALYST", "VIEWER"]))
):
    """
    All authenticated users can view, but response varies by role.
    """
    resource = {"id": resource_id, "name": "Example"}
    
    # ADMIN sees additional fields
    if current_user.role == "ADMIN":
        resource["sensitive_data"] = "admin-only-info"
    
    return resource


# ============================================================================
# ANTI-PATTERNS (DON'T DO THIS)
# ============================================================================

# ❌ BAD: Hardcoding role checks inside endpoint
@router.post("/bad-example")
async def bad_example(current_user: User = Depends(require_any_role(["ADMIN"]))):
    # Don't do manual role checks - use dependencies!
    if current_user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="Not authorized")
    # This is redundant and error-prone
    return {"bad": "practice"}


# ❌ BAD: No role check at all (if you need protection)
@router.delete("/unprotected/{id}")
async def unprotected_delete(id: int):
    # Any authenticated user can delete!
    # This is dangerous for destructive operations
    return {"deleted": id}


# ✅ GOOD: Use role dependencies consistently
@router.delete("/protected/{id}")
async def protected_delete(
    id: int,
    current_user: User = Depends(require_admin())
):
    # Clear, explicit, reusable
    return {"deleted": id, "by": current_user.name}
