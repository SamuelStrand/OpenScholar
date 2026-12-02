from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health
from app.api.v1 import router
from app.core.config import Settings
from app.core.exception_handlers import register_exception_handlers
from app.core.lifespan import lifespan
from app.core.middleware import RequestSizeLimit, SafeRequestErrors
from app.core.rate_limit import SlidingWindowLimiter


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    application = FastAPI(
        title="OpenScholar API",
        version="0.1.0",
        description="Account-free educational opportunity discovery.",
        lifespan=lifespan,
        redoc_url=None,
    )
    application.state.settings = settings
    application.state.submission_limiter = SlidingWindowLimiter(
        settings.submission_rate_limit, settings.submission_rate_window_seconds
    )
    register_exception_handlers(application)
    application.add_middleware(RequestSizeLimit, limit=settings.max_request_bytes)
    application.add_middleware(SafeRequestErrors)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "HEAD"],
        allow_headers=["Accept", "Content-Type"],
    )
    application.include_router(health.router)
    application.include_router(router.router)
    return application


app = create_app()
