from urllib.parse import urlparse

from fastapi import APIRouter, BackgroundTasks, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.config import settings
from app.services.error_alerts import schedule_frontend_error_alert
from app.services.rate_limit import check_rate_limit_window, get_client_ip

router = APIRouter(prefix="/api/v1/client-errors", tags=["Monitoring"])


class ClientErrorReport(BaseModel):
    incident_id: str = Field(..., pattern=r"^[A-F0-9]{4,12}$")
    error_name: str = Field(..., min_length=1, max_length=120)
    message: str = Field(..., min_length=1, max_length=500)
    stack: str | None = Field(default=None, max_length=4000)
    route: str = Field(..., min_length=1, max_length=300)
    component: str | None = Field(default=None, max_length=120)
    release: str | None = Field(default=None, max_length=40)


def _extract_origin(raw: str | None) -> str | None:
    if not raw:
        return None
    parsed = urlparse(raw.strip())
    if parsed.scheme and parsed.netloc:
        return f"{parsed.scheme.lower()}://{parsed.netloc.lower()}"
    return None


def _verify_client_origin(request: Request) -> None:
    if settings.APP_ENV.lower() != "production":
        return
    raw_source = request.headers.get("origin") or request.headers.get("referer")
    origin = _extract_origin(raw_source)
    allowed = {o.rstrip("/").lower() for o in settings.cors_origins_list if o}
    self_origin = _extract_origin(str(request.base_url))
    if self_origin:
        allowed.add(self_origin)
    if not origin or origin not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Origin not allowed",
        )


@router.post("", status_code=status.HTTP_202_ACCEPTED)
def report_client_error(
    payload: ClientErrorReport,
    request: Request,
    background_tasks: BackgroundTasks,
):
    _verify_client_origin(request)
    ip = get_client_ip(request)
    check_rate_limit_window(f"client_error:ip:{ip}", limit=5, window_seconds=60)
    check_rate_limit_window("client_error:global", limit=30, window_seconds=60)

    notified = schedule_frontend_error_alert(
        incident_id=payload.incident_id,
        error_name=payload.error_name,
        message=payload.message,
        stack=payload.stack,
        route=payload.route,
        component=payload.component,
        release=payload.release,
        request=request,
        background_tasks=background_tasks,
    )
    return {
        "accepted": True,
        "incident_id": payload.incident_id,
        "notified": notified,
    }
