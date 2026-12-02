import pytest

from app.core.exceptions import RateLimitError
from app.core.rate_limit import SlidingWindowLimiter


def test_sliding_window_allows_requests_after_the_window() -> None:
    limiter = SlidingWindowLimiter(limit=2, window_seconds=60)
    limiter.check("a", now=0)
    limiter.check("a", now=10)
    limiter.check("b", now=10)
    with pytest.raises(RateLimitError) as error:
        limiter.check("a", now=30)
    assert error.value.retry_after == 30
    limiter.check("a", now=61)


def test_limiter_bounds_tracked_clients() -> None:
    limiter = SlidingWindowLimiter(limit=1, window_seconds=60, max_keys=3)
    for number in range(10):
        limiter.check(f"client-{number}", now=number)
    assert len(limiter._hits) <= 3
