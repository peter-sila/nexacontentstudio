
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Request,
    status,
)
from sqlalchemy.orm import Session

from app.api.dependencies import require_permission
from app.database import get_db
from app.models import User, AuditLog
from app.schemas.content_library import ContentUpdate
from app.services.n8n_client import call_n8n_webhook


router = APIRouter(
    prefix="/content-library",
    tags=["Content Library"],
)


WEBHOOK_PATH = "webhook/nexa/content-library"


@router.get("")
async def list_content(
    search: str | None = Query(default=None, max_length=200),
    platform: str | None = Query(default=None, max_length=50),
    review_status: str | None = Query(default=None, max_length=50),
    current_user: User = Depends(
        require_permission("content.read")
    ),
):
    """Retrieve generated content through n8n."""

    result = await call_n8n_webhook(
        webhook_path=WEBHOOK_PATH,
        payload={"action": "list"},
    )

    if not isinstance(result, dict) or not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to retrieve content library.",
        )

    items = result.get("data", [])

    if not isinstance(items, list):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Invalid content library response.",
        )

    if search:
        term = search.strip().casefold()

        items = [
            item for item in items
            if term in " ".join(
                str(item.get(field, ""))
                for field in (
                    "Topic",
                    "Caption",
                    "Content_Body",
                    "Hashtags",
                )
            ).casefold()
        ]

    if platform:
        items = [
            item for item in items
            if str(item.get("Platform", "")).casefold()
            == platform.strip().casefold()
        ]

    if review_status:
        items = [
            item for item in items
            if str(item.get("Review_Status", "")).casefold()
            == review_status.strip().casefold()
        ]

    return {
        "success": True,
        "count": len(items),
        "data": items,
    }


@router.get("/{content_id}")
async def get_content(
    content_id: str,
    current_user: User = Depends(
        require_permission("content.read")
    ),
):
    """Retrieve one generated content item."""

    result = await call_n8n_webhook(
        webhook_path=WEBHOOK_PATH,
        payload={
            "action": "get",
            "Content_ID": content_id,
        },
    )

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Invalid automation service response.",
        )

    if not result.get("success"):
        if result.get("message") == "Content not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content not found.",
            )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to retrieve content.",
        )

    return {
        "success": True,
        "data": result.get("data"),
    }


@router.patch("/{content_id}")
async def update_content(
    content_id: str,
    content: ContentUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("content.update")
    ),
):
    """Update generated content through n8n."""

    updates = content.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one field to update.",
        )

    result = await call_n8n_webhook(
        webhook_path=WEBHOOK_PATH,
        payload={
            "action": "update",
            "Content_ID": content_id,
            **updates,
        },
    )

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Invalid automation service response.",
        )

    if not result.get("success"):
        if result.get("message") == "Content not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content not found.",
            )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to update content.",
        )

    audit_log = AuditLog(
        user_id=current_user.id,
        action="UPDATE",
        resource_type="generated_content",
        resource_id=content_id,
        details={
            "updated_fields": list(updates.keys()),
        },
        ip_address=(
            request.client.host if request.client else None
        ),
        user_agent=request.headers.get("user-agent"),
    )

    db.add(audit_log)
    db.commit()

    return {
        "success": True,
        "message": "Content updated successfully.",
        "data": result.get("data"),
    }
