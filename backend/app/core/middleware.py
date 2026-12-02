from logging import getLogger

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.exception_handlers import error_response


class SafeRequestErrors:
    """Return a generic error before the response starts and log only the exception type."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        started = False

        async def send_response(message: Message) -> None:
            nonlocal started
            if message["type"] == "http.response.start":
                started = True
            await send(message)

        try:
            await self.app(scope, receive, send_response)
        except Exception as exc:
            if started:
                raise
            getLogger(__name__).error("Unhandled application error (%s)", type(exc).__name__)
            response = error_response(500, "internal_error", "The request could not be completed.")
            await response(scope, receive, send)


class RequestSizeLimit:
    """Bound buffered request bodies, including chunked requests."""

    def __init__(self, app: ASGIApp, limit: int) -> None:
        self.app = app
        self.limit = limit

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        query = scope.get("query_string", b"")
        if len(query) > 8192:
            await error_response(414, "query_too_large", "The query is too long.")(
                scope, receive, send
            )
            return

        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > self.limit:
                response = error_response(413, "body_too_large", "The request body is too large.")
                await response(scope, receive, send)
                return
            body.extend(chunk)
            if not message.get("more_body", False):
                break

        async def receive_body() -> Message:
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        delivered = False
        await self.app(scope, receive_body, send)
