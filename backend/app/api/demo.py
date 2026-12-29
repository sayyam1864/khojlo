"""Restores the public live demo. Vercel Cron calls it daily (see vercel.json) with
`Authorization: Bearer <CRON_SECRET>`; without DEMO_MODE and CRON_SECRET it doesn't exist."""
import hmac

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.services import demo_service

router = APIRouter(prefix="/cron", tags=["demo"], include_in_schema=False)


def require_cron_secret(request: Request) -> None:
    if not settings.DEMO_MODE or not settings.CRON_SECRET:
        raise HTTPException(status_code=404, detail="Not Found")
    given = request.headers.get("authorization", "").encode()
    if not hmac.compare_digest(given, f"Bearer {settings.CRON_SECRET}".encode()):
        raise HTTPException(status_code=401, detail="Not authorised")


@router.get("/reset-demo", dependencies=[Depends(require_cron_secret)])
def reset_demo(db: Session = Depends(get_db)) -> dict[str, str]:
    demo_service.upgrade_schema()
    return {"status": "ok", "seeded": str(demo_service.reset_demo(db))}
