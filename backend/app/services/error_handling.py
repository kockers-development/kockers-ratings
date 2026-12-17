import logging
import secrets

from fastapi import BackgroundTasks, Request
from fastapi.responses import JSONResponse

from app.services.error_alerts import schedule_backend_error_alert

logger = logging.getLogger("kockers")


def generate_incident_id() -> str:
    return secrets.token_hex(3).upper()


def notify_backend_error(
    *,
    incident_id: str,
    exc: BaseException,
    request: Request,
    background_tasks: BackgroundTasks,
) -> bool:
    return schedule_backend_error_alert(
        incident_id=incident_id,
        exc=exc,
        request=request,
        background_tasks=background_tasks,
    )


class UnhandledExceptionMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        response_started = False

        async def tracking_send(message):
            nonlocal response_started
            if message.get("type") == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, receive, tracking_send)
        except Exception as exc:
            incident_id = generate_incident_id()
            request = Request(scope)
            logger.exception(
                "Unhandled server error [%s] %s %s",
                incident_id,
                request.method,
                request.url.path,
            )
            if response_started:
                raise

            background_tasks = BackgroundTasks()
            notified = False
            try:
                notified = bool(
                    notify_backend_error(
                        incident_id=incident_id,
                        exc=exc,
                        request=request,
                        background_tasks=background_tasks,
                    )
                )
            except Exception:
                logger.exception(
                    "Error notification hook failed for incident [%s]",
                    incident_id,
                )

            response = JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal server error",
                    "error_code": "INTERNAL_ERROR",
                    "incident_id": incident_id,
                    "notified": notified,
                },
                headers={"X-Incident-Id": incident_id},
                background=background_tasks if background_tasks.tasks else None,
            )
            await response(scope, receive, send)
