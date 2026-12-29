"""The visitor's IP address, used to throttle failed sign-ins."""
from fastapi import Request

from app.core.config import settings


def client_ip(request: Request) -> str:
    """The direct peer, or the address the hosting proxy reports when it can be trusted.

    A visitor can send these headers too, so they only count with TRUST_PROXY_HEADERS, on a
    host that always overwrites them (Vercel does).
    """
    if settings.TRUST_PROXY_HEADERS:
        forwarded = request.headers.get("x-real-ip") or request.headers.get(
            "x-forwarded-for", "").split(",")[0]
        if forwarded.strip():
            return forwarded.strip()
    return request.client.host if request.client else "unknown"
