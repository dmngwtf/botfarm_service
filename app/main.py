import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.auth import router as auth_router
from app.api.user import router as user_router
from app.config import get_settings
from app.db.session import engine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("botfarm")

settings = get_settings()


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run Alembic migrations on startup (skipped during tests)."""
    if not app.state.__dict__.get("testing", False):
        from alembic import command
        from alembic.config import Config

        alembic_ini_path = "/app/alembic.ini"
        logger.info("Using alembic.ini: %s", alembic_ini_path)
        try:
            cfg = Config(alembic_ini_path)
            command.upgrade(cfg, "head")
            logger.info("Migrations applied successfully")
        except Exception as exc:
            logger.error("Migration failed: %s", exc, exc_info=True)
            raise

    logger.info("BotFarm service started [env=%s]", settings.APP_ENV)
    yield
    await engine.dispose()
    logger.info("BotFarm service stopped")


# ── App factory ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="BotFarm Service",
    description="Manages pool of VK bot accounts with locking semantics.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Global exception handler ──────────────────────────────────────────────────

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("Unhandled error on %s %s: %s", request.method, request.url, exc, exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


# ── Routers ───────────────────────────────────────────────────────────────────

API_V1 = "/api/v1"

app.include_router(auth_router, prefix=f"{API_V1}/auth", tags=["auth"])
app.include_router(user_router, prefix=f"{API_V1}/users", tags=["users"])


# ── Service endpoints ─────────────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
async def root() -> dict:
    return {"message": "BotFarm service is running", "docs": "/api/docs"}


@app.get("/health", tags=["ops"], summary="Liveness + readiness probe")
async def health() -> JSONResponse:
    """Returns 200 when DB is reachable, 503 otherwise."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return JSONResponse({"status": "healthy", "db": "ok"})
    except Exception as exc:  # pragma: no cover
        logger.error("Health check failed: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "unhealthy", "db": "unreachable"},
        )

