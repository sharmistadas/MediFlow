"""MediFlow FastAPI application entry point."""
from __future__ import annotations

import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.logging import get_logger
from app.core.openai_client import OpenAIServiceError
from app.database.connection import init_db, seed_db

logger = get_logger("mediflow.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.db_file.parent.mkdir(parents=True, exist_ok=True)
    init_db()
    seed_db()
    # Fill embeddings for seeded chunks when they are still empty.
    try:
        from app.services.document_service import bootstrap_embeddings
        bootstrap_embeddings()
    except Exception as exc:  # pragma: no cover - startup should never break
        logger.warning("Embedding bootstrap skipped: %s", exc)
    logger.info("%s started (database: %s)", settings.APP_NAME, settings.db_file)
    yield
    logger.info("%s stopped", settings.APP_NAME)


app = FastAPI(
    title="MediFlow API",
    version="1.0.0",
    description="AI-powered hospital management demo - independent educational project.",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# Simple in-memory sliding-window rate limiter (per client IP).
# For multi-worker production deployments, replace with Redis-based limiting.
# ---------------------------------------------------------------------------
_hits: dict[str, deque[float]] = defaultdict(deque)


@app.middleware("http")
async def rate_limit(request: Request, call_next):
    if request.url.path.startswith("/api"):
        now = time.time()
        ip = request.client.host if request.client else "unknown"
        window = _hits[ip]
        while window and now - window[0] > 60:
            window.popleft()
        if len(window) >= settings.RATE_LIMIT_PER_MINUTE:
            return JSONResponse(status_code=429, content={"detail": "Too many requests. Try again later."})
        window.append(now)
    return await call_next(request)


# Added after rate_limit so CORSMiddleware is outermost (Starlette applies the
# most recently added middleware first). Otherwise 429 responses short-circuit
# before CORS headers are added and browsers report an opaque "Network Error".
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


@app.exception_handler(OpenAIServiceError)
async def openai_service_error_handler(request: Request, exc: OpenAIServiceError):
    logger.warning("OpenAI service error on %s %s (%s)", request.method, request.url.path, exc.error_type)
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "error_type": exc.error_type},
    )


def _json_safe(obj):
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_json_safe(v) for v in obj]
    return str(obj)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid request data", "errors": _json_safe(exc.errors())},
    )


@app.exception_handler(Exception)
async def unexpected_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


from app.api import ai, auth, appointments, chat, dashboard, departments, doctors, documents, health, patients, portal, reports_export  # noqa: E402

for router in (
    ai.router, auth.router, patients.router, doctors.router, departments.router,
    appointments.router, dashboard.router, chat.router, documents.router, health.router,
    portal.router, reports_export.router,
):
    app.include_router(router)

# serve uploaded files (reports) for authenticated download endpoints use FileResponse;
# this mount is handy for local dev/admin preview of non-sensitive static exports.
if settings.upload_dir.exists():
    app.mount('/uploads', StaticFiles(directory=str(settings.upload_dir)), name='uploads')


@app.get("/", tags=["health"])
def root():
    return {"message": "MediFlow API is running", "docs": "/docs", "disclaimer": "Independent educational demo"}
