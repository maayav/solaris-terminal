"""Request/Response logging middleware."""

import time
from typing import Callable

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = structlog.get_logger()


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging HTTP requests and responses."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Response]
    ) -> Response:
        """Process request and log details.
        
        Args:
            request: Incoming HTTP request.
            call_next: Next middleware/handler in chain.
            
        Returns:
            Response: HTTP response.
        """
        # Skip logging for OPTIONS preflight requests to reduce noise
        if request.method == "OPTIONS":
            return await call_next(request)
            
        start_time = time.time()
        
        # Extract request details
        client_host = request.client.host if request.client else "unknown"
        method = request.method
        url = str(request.url)
        path = request.url.path
        
        # Log request
        request_logger = logger.bind(
            request_id=request.headers.get("X-Request-ID", "unknown"),
            client_ip=client_host,
            method=method,
            path=path,
            user_agent=request.headers.get("user-agent", "unknown"),
        )
        
        request_logger.debug("request_started")
        
        try:
            response = await call_next(request)
            
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Log response
            request_logger.info(
                "request_completed",
                status_code=response.status_code,
                duration_ms=round(duration_ms, 2),
                content_length=response.headers.get("content-length"),
            )
            
            # Add response headers
            response.headers["X-Response-Time"] = f"{duration_ms:.2f}ms"
            
            return response
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            
            request_logger.error(
                "request_failed",
                error=str(e),
                error_type=type(e).__name__,
                duration_ms=round(duration_ms, 2),
            )
            raise
