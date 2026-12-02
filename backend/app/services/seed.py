
from sqlalchemy.orm import Session

from app.models import Role, Permission, role_permissions


DEFAULT_ROLES = [
    ("Super Admin", "Full access to all application features."),
    ("Admin", "Manages application users and settings."),
    ("Editor", "Creates and manages content."),
    ("Reviewer", "Reviews and approves generated content."),
    ("Viewer", "Read-only access to application data."),
]

DEFAULT_PERMISSIONS = [
    ("dashboard.read", "View dashboard", "dashboard"),
    ("users.read", "View users", "users"),
    ("users.create", "Create users", "users"),
    ("users.update", "Update users", "users"),
    ("users.delete", "Delete users", "users"),
    ("settings.read", "View settings", "settings"),
    ("settings.update", "Update settings", "settings"),
    ("content.read", "View content", "content"),
    ("content.create", "Create content", "content"),
    ("content.update", "Update content", "content"),
    ("content.delete", "Delete content", "content"),
    ("content.approve", "Approve content", "content"),
    ("publishing.read", "View publishing queue", "publishing"),
    ("publishing.manage", "Manage publishing queue", "publishing"),
    ("audit.read", "View audit logs", "audit"),
]

ROLE_PERMISSION_CODES = {
    "Super Admin": [item[0] for item in DEFAULT_PERMISSIONS],

    "Admin": [
        item[0] for item in DEFAULT_PERMISSIONS
        if item[0] != "users.delete"
    ],

    "Editor": [
        "dashboard.read",
        "content.read",
        "content.create",
        "content.update",
    ],

    "Reviewer": [
        "dashboard.read",
        "content.read",
        "content.approve",
    ],

    "Viewer": [
        "dashboard.read",
        "content.read",
        "publishing.read",
    ],
}


def seed_database(db: Session):
    try:
        # Create roles
        for name, description in DEFAULT_ROLES:
            role = db.query(Role).filter_by(name=name).first()

            if not role:
                db.add(Role(name=name, description=description))

        # Create permissions
        for code, description, module in DEFAULT_PERMISSIONS:
            permission = db.query(Permission).filter_by(code=code).first()

            if not permission:
                db.add(
                    Permission(
                        name=code,
                        code=code,
                        description=description,
                        module=module,
                    )
                )

        db.flush()

                # Assign permissions to roles
        for role_name, permission_codes in ROLE_PERMISSION_CODES.items():
            role = db.query(Role).filter_by(name=role_name).first()

            if role is None:
                raise ValueError(f"Role not found: {role_name}")

            for code in permission_codes:
                permission = (
                    db.query(Permission).filter_by(code=code).first()
                )

                if permission is None:
                    raise ValueError(f"Permission not found: {code}")

                existing = db.execute(
                    role_permissions.select().where(
                        role_permissions.c.role_id == role.id,
                        role_permissions.c.permission_id == permission.id,
                    )
                ).first()

                if existing is None:
                    db.execute(
                        role_permissions.insert().values(
                            role_id=role.id,
                            permission_id=permission.id,
                        )
                    )

        db.commit()

    except Exception:
        db.rollback()
        raise
