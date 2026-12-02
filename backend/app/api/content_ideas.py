
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    status,
)
from sqlalchemy.orm import Session

from app.api.dependencies import require_permission
from app.database import get_db
from app.models import User, AuditLog
from app.schemas.content_ideas import (
    ContentIdeaCreate,
    ContentIdeaUpdate,
)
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
    """Retrieve content ideas from Google Sheets through n8n."""

    result = await call_n8n_webhook(
        webhook_path="webhook/nexa/content-ideas",
        payload={"action": "list"},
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


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_content_idea(
    idea: ContentIdeaCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("content.create")
    ),
):
    """Create a content idea in Google Sheets through n8n."""

    idea_id = f"IDEA-{uuid4().hex[:16].upper()}"
    created_at = datetime.now(timezone.utc).isoformat()

    idea_data = {
        "Idea_ID": idea_id,
        **idea.model_dump(),
        "Status": "New",
        "Created_At": created_at,
    }

    result = await call_n8n_webhook(
        webhook_path="webhook/nexa/content-ideas",
        payload={
            "action": "create",
            **idea_data,
        },
    )

    if not isinstance(result, dict) or not result.get("success"):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to create the content idea.",
        )

    audit_log = AuditLog(
        user_id=current_user.id,
        action="CREATE",
        resource_type="content_idea",
        resource_id=idea_id,
        details={
            "topic": idea.Topic,
            "platform": idea.Target_Platform,
            "priority": idea.Priority,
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
        "message": "Content idea created successfully.",
        "data": result.get("data", idea_data),
    }


@router.patch("/{idea_id}")
async def update_content_idea(
    idea_id: str,
    idea: ContentIdeaUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("content.update")
    ),
):
    """Update an existing content idea through n8n."""

    updates = idea.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one field to update.",
        )

    result = await call_n8n_webhook(
        webhook_path="webhook/nexa/content-ideas",
        payload={
            "action": "update",
            "Idea_ID": idea_id,
            **updates,
        },
    )

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Invalid response from automation service.",
        )

    if not result.get("success"):
        if result.get("message") == "Content idea not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content idea not found.",
            )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to update the content idea.",
        )

    audit_log = AuditLog(
        user_id=current_user.id,
        action="UPDATE",
        resource_type="content_idea",
        resource_id=idea_id,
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
        "message": "Content idea updated successfully.",
        "data": result.get("data"),
    }


@router.patch("/{idea_id}/archive")
async def archive_content_idea(
    idea_id: str,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_permission("content.update")
    ),
):
    """Archive a content idea without deleting its history."""

    result = await call_n8n_webhook(
        webhook_path="webhook/nexa/content-ideas",
        payload={
            "action": "archive",
            "Idea_ID": idea_id,
        },
    )

    if not isinstance(result, dict):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Invalid response from automation service.",
        )

    if not result.get("success"):
        message = result.get("message")

        if message == "Content idea not found":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Content idea not found.",
            )

        if message == "Content idea is already archived":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Content idea is already archived.",
            )

        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Unable to archive the content idea.",
        )

    audit_log = AuditLog(
        user_id=current_user.id,
        action="ARCHIVE",
        resource_type="content_idea",
        resource_id=idea_id,
        details={"status": "Archived"},
        ip_address=(
            request.client.host if request.client else None
        ),
        user_agent=request.headers.get("user-agent"),
    )

    db.add(audit_log)
    db.commit()

    return {
        "success": True,
        "message": "Content idea archived successfully.",
        "data": result.get("data"),
    }
