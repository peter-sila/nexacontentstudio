
from fastapi import APIRouter, Depends
from app.api.dependencies import get_current_user
from app.models import User
from app.services.n8n_client import call_n8n_webhook

router = APIRouter(prefix="/n8n", tags=["n8n Integration"])


@router.get("/test")
async def test_n8n_connection(
    current_user: User = Depends(get_current_user),
):
    result = await call_n8n_webhook(
        webhook_path="webhook/nexa-integration-test",
        payload={
            "source": "nexa-backend",
            "username": current_user.username,
        },
    )

    return {
        "backend": "connected",
        "n8n_response": result,
    }
