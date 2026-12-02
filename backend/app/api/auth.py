import os
import secrets
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, UserRole, Role
from app.schemas.auth import AdminCreate
from app.services.security import hash_password
from datetime import datetime, timedelta, timezone
from app.api.dependencies import get_current_user
from app.models import User, UserRole, Role

from fastapi.security import OAuth2PasswordRequestForm

from app.schemas.auth import LoginRequest
from app.services.jwt import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from app.services.security import verify_password

router = APIRouter(tags=["Authentication"])


@router.post("/auth/bootstrap", status_code=status.HTTP_201_CREATED)
def create_initial_admin(
    data: AdminCreate,
    x_bootstrap_token: str | None = Header(
        default=None,
        alias="X-Bootstrap-Token"
    ),
    db: Session = Depends(get_db),
):
    expected_token = os.getenv("BOOTSTRAP_TOKEN")

    if not expected_token:
        raise HTTPException(
            status_code=503,
            detail="Admin bootstrap is not configured."
        )

    if not x_bootstrap_token or not secrets.compare_digest(
        x_bootstrap_token, expected_token
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid bootstrap token."
        )

    if db.query(User).count() > 0:
        raise HTTPException(
            status_code=409,
            detail="Initial admin has already been created."
        )

    existing_user = db.query(User).filter(
        (User.username == data.username) |
        (User.email == data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username or email already exists."
        )

    admin_role = db.query(Role).filter_by(
        name="Super Admin"
    ).first()

    if admin_role is None:
        raise HTTPException(
            status_code=500,
            detail="Super Admin role has not been initialized."
        )

    try:
        admin = User(
            username=data.username,
            email=data.email,
            full_name=data.full_name,
            password_hash=hash_password(data.password),
            is_active=True,
            is_verified=True,
        )

        db.add(admin)
        db.flush()

        db.add(
            UserRole(
                user_id=admin.id,
                role_id=admin_role.id,
            )
        )

        db.commit()
        db.refresh(admin)

        return {
            "message": "Initial Super Admin created successfully.",
            "user": {
                "id": admin.id,
                "username": admin.username,
                "email": admin.email,
                "full_name": admin.full_name,
                "role": admin_role.name,
            },
        }

    except Exception:
        db.rollback()
        raise


@router.post("/auth/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(
        User.username == data.username
    ).first()

    if (
        not user
        or not verify_password(data.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive.",
        )

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }


@router.get("/auth/me")
def get_my_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roles = (
        db.query(Role.name)
        .join(UserRole, UserRole.role_id == Role.id)
        .filter(UserRole.user_id == current_user.id)
        .all()
    )

    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "is_active": current_user.is_active,
        "roles": [role[0] for role in roles],
    }

