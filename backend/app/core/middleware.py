from starlette.types import ASGIApp, Receive, Scope, Send

from app.core.exception_handlers import error_response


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
            body.extend(message.get("body", b""))
            if len(body) > self.limit:
                response = error_response(413, "body_too_large", "The request body is too large.")
                await response(scope, receive, send)
                return
            if not message.get("more_body", False):
                break

        async def receive_body() -> dict:
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        delivered = False
        await self.app(scope, receive_body, send)
