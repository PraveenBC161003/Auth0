from functools import wraps
from fastapi import Depends
from app.auth.dependencies import get_current_user
from app.auth.errors import AuthError


def require_permissions(*required: str):
    """
    Dependency factory that checks the token contains all required permissions.
    Usage: Depends(require_permissions("read:cloud", "write:cloud"))
    """
    async def permission_checker(user: dict = Depends(get_current_user)) -> dict:
        token_permissions: list = user.get("permissions", [])
        missing = [p for p in required if p not in token_permissions]
        if missing:
            raise AuthError(
                f"Insufficient permissions. Missing: {', '.join(missing)}", 403
            )
        return user

    return permission_checker
