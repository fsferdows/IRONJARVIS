"""
JARVIS API — Middleware
=======================
Request-level middleware for timing, request IDs, error catching, and logging.
"""

import time
import uuid
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response, JSONResponse

from jarvis_api.logging_config import get_logger
from jarvis_api.exceptions import JarvisAPIError

logger = get_logger("middleware")


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Attach request_id, measure timing, catch unhandled exceptions."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4())[:12])
        request.state.request_id = request_id
        request.state.start_time = time.time()

        try:
            response = await call_next(request)
        except JarvisAPIError as exc:
            # Known API errors → structured JSON response
            elapsed = (time.time() - request.state.start_time) * 1000
            logger.error(
                f"{request.method} {request.url.path} → {exc.status_code}",
                extra={"request_id": request_id, "timing_ms": round(elapsed),
                       "endpoint": request.url.path, "error": exc.message},
            )
            body = exc.to_dict()
            body["request_id"] = request_id
            return JSONResponse(status_code=exc.status_code, content=body)
        except Exception as exc:
            # Unknown errors → 500
            elapsed = (time.time() - request.state.start_time) * 1000
            logger.exception(
                f"Unhandled error on {request.method} {request.url.path}",
                extra={"request_id": request_id, "timing_ms": round(elapsed),
                       "endpoint": request.url.path},
            )
            return JSONResponse(status_code=500, content={
                "success": False,
                "error": "Internal server error",
                "error_code": "INTERNAL_ERROR",
                "request_id": request_id,
            })

        # Log request completion
        elapsed = (time.time() - request.state.start_time) * 1000
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Timing-MS"] = str(round(elapsed))

        if elapsed > 5000:
            logger.warning(
                f"Slow request: {request.method} {request.url.path} ({elapsed:.0f}ms)",
                extra={"request_id": request_id, "timing_ms": round(elapsed),
                       "endpoint": request.url.path},
            )

        return response
