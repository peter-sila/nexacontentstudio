
from fastapi import APIRouter, Depends

from app.api.dependencies import require_permission
from app.models import User


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/test")
def dashboard_test(
    current_user: User = Depends(
        require_permission("dashboard.read")
    ),
):
    return {
        "message": "Protected dashboard access granted.",
        "username": current_user.username,
    }
