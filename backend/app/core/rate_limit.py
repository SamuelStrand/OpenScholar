from collections import deque
from math import ceil
from time import monotonic

from fastapi import Request

from app.core.exceptions import RateLimitError


class SlidingWindowLimiter:
    """Bound actions per key in a single API process.

    The counter lives in memory, so limits reset on restart and are per worker. That is enough
    for the single-process deployment. Multiple workers would need a shared store.
    """

    def __init__(self, limit: int, window_seconds: int, max_keys: int = 10_000) -> None:
        self.limit = limit
        self.window = window_seconds
        self.max_keys = max_keys
        self._hits: dict[str, deque[float]] = {}

    def check(self, key: str, now: float | None = None) -> None:
        now = monotonic() if now is None else now
        hits = self._hits.setdefault(key, deque())
        while hits and hits[0] <= now - self.window:
            hits.popleft()
        if len(hits) >= self.limit:
            raise RateLimitError(max(1, ceil(hits[0] + self.window - now)))
        hits.append(now)
        if len(self._hits) > self.max_keys:
            self._evict(now)

    def _evict(self, now: float) -> None:
        for key in [
            key for key, hits in self._hits.items() if not hits or hits[-1] <= now - self.window
        ]:
            del self._hits[key]
        while len(self._hits) > self.max_keys:
            del self._hits[next(iter(self._hits))]


def client_key(request: Request) -> str:
    header = request.app.state.settings.client_ip_header
    if header and (value := request.headers.get(header)):
        return value.split(",")[0].strip()[:64]
    return request.client.host if request.client else "unknown"
