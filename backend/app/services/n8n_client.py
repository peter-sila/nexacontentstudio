
import os

import httpx
from fastapi import HTTPException, status


N8N_BASE_URL = os.getenv("N8N_BASE_URL", "http://n8n:5678")
N8N_WEBHOOK_SECRET = os.getenv("N8N_WEBHOOK_SECRET")


async def call_n8n_webhook(
    webhook_path: str,
    payload: dict | None = None,
    method: str = "POST",
):
    """Send an authenticated request from FastAPI to an n8n webhook."""

    if not N8N_WEBHOOK_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Automation authentication is not configured.",
        )

    if (
        not webhook_path
        or webhook_path.startswith(("http://", "https://"))
        or "?" in webhook_path
        or "#" in webhook_path
    ):
        raise ValueError("Provide a valid relative n8n webhook path.")

    url = f"{N8N_BASE_URL.rstrip('/')}/{webhook_path.lstrip('/')}"

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=method.upper(),
                url=url,
                headers={
                    "X-Nexa-Webhook-Secret": N8N_WEBHOOK_SECRET
                },
                json=payload if method.upper() != "GET" else None,
            )

        response.raise_for_status()

        try:
            return response.json()
        except ValueError:
            return {"message": response.text}

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="The automation service timed out.",
        )

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The automation service returned an error.",
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The automation service is unavailable.",
        )
