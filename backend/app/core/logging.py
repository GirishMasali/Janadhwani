import logging
import sys
import time
import uuid

# Configure root structured logger
logger = logging.getLogger("janadhwani")
logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "module": "%(name)s", "message": "%(message)s"}'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)


class StructuredLoggingMiddleware:
    """Pure ASGI logging middleware that avoids Starlette BaseHTTPMiddleware socketpair deadlocks on Windows."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        request_id = headers.get(b"x-request-id", str(uuid.uuid4()).encode()).decode()
        start_time = time.perf_counter()

        method = scope.get("method", "UNKNOWN")
        path = scope.get("path", "")
        client = scope.get("client")
        client_host = client[0] if client else "unknown"

        logger.info(
            f"Incoming request: id={request_id} method={method} path={path} client={client_host}"
        )

        status_code = [200]

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                status_code[0] = message.get("status", 200)
                # Inject tracing headers
                headers_list = list(message.get("headers", []))
                headers_list.append((b"x-request-id", request_id.encode()))
                process_time = (time.perf_counter() - start_time) * 1000
                headers_list.append((b"x-process-time-ms", f"{process_time:.2f}".encode()))
                message["headers"] = headers_list

            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
            process_time = (time.perf_counter() - start_time) * 1000
            logger.info(
                f"Request completed: id={request_id} status={status_code[0]} latency_ms={process_time:.2f}"
            )
        except Exception as exc:
            process_time = (time.perf_counter() - start_time) * 1000
            logger.error(
                f"Unhandled request error: id={request_id} error={type(exc).__name__}: {str(exc)} latency_ms={process_time:.2f}"
            )
            raise exc
