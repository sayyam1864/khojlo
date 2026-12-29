"""The public live demo (DEMO_MODE): shared demo accounts on a database reset every day.

Every visitor signs in to the same few seeded accounts, so nobody may delete one or change
its role, and the daily reset removes whatever visitors added, their sign-ups included.
"""
from __future__ import annotations

import secrets

from alembic import command
from alembic.config import Config
from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core import ttl_cache
from app.core.config import settings
from app.core.security import hash_password
from app.db import seed as demo_seed
from app.db.schema_check import BACKEND_DIR
from app.models.tombstone import Tombstone
from app.models.user import User, UserRole

SHARED_DOMAIN = "@khojlo.app"


def is_shared_account(user: User) -> bool:
    return settings.DEMO_MODE and user.email.lower().endswith(SHARED_DOMAIN)


def protect_shared_account(user: User) -> None:
    """Refuse a change that would break a demo account for the next visitor."""
    if is_shared_account(user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This demo account is shared by every visitor, so that is switched off. "
                   "Create your own account to try it.",
        )


def upgrade_schema() -> None:
    """`alembic upgrade head`, so a new hosted database needs no manual step."""
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    command.upgrade(config, "head")


def reset_demo(db: Session) -> demo_seed.SeedReport:
    """Delete everything and seed again, in one transaction. Only ever in demo mode."""
    if not settings.DEMO_MODE:
        raise RuntimeError("Refusing to wipe the database: DEMO_MODE is off")
    demo_seed.reset(db, commit=False)
    db.execute(delete(Tombstone))
    db.expire_all()
    report = demo_seed.seed(db, commit=False)
    # The seeded password is public. An admin sees every account's email address, so the
    # admin's password never is: it comes from the environment, or nobody knows it.
    password = settings.DEMO_ADMIN_PASSWORD or secrets.token_urlsafe(32)
    for admin in db.scalars(select(User).where(User.role == UserRole.admin)):
        admin.hashed_password = hash_password(password)
    db.commit()
    ttl_cache.clear()
    return report
