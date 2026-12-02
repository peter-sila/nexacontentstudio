
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies import require_permission
from app.models import User
from app.services.n8n_client import call_n8n_webhook


router = APIRouter(
    prefix="/content-ideas",
    tags=["Content Ideas"],
)


@router.get("")
async def list_content_ideas(
    current_user: User = Depends(
        require_permission("content.read")
    ),
):
    """
    Retrieve content ideas from Google Sheets through n8n.
    """

    result = await call_n8n_webhook(
        webhook_path="webhook/nexa/content-ideas",
        payload={
            "action": "list",
        },
    )

    if not isinstance(result, dict) or not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to retrieve content ideas.",
        )

    return {
        "success": True,
        "count": result.get("count", 0),
        "data": result.get("data", []),
    }
