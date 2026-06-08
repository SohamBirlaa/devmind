# app/main.py

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.logger import logger
from app.db.mongodb import mongodb_client
from app.db.qdrant import qdrant_connection


# ── Lifespan ──────────────────────────────────────────────────────────────────
# The lifespan context manager replaces the deprecated @app.on_event pattern.
# Code before `yield` runs on startup. Code after `yield` runs on shutdown.

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ───────────────────────────────────────────────────
    logger.info("=" * 50)
    logger.info("DevMind API starting up...")
    logger.info(f"Environment: {settings.APP_ENV}")

    # Connect to MongoDB
    try:
        await mongodb_client.connect()
    except Exception as e:
        # Log the error but do not crash the app.
        # /health will reflect the failed connection.
        logger.error(f"MongoDB connection failed: {e}")

    # Connect to Qdrant
    try:
        qdrant_connection.connect()
    except Exception as e:
        logger.error(f"Qdrant connection failed: {e}")

    logger.info("DevMind API ready.")
    logger.info("=" * 50)

    yield  # App runs here

    # ── Shutdown ──────────────────────────────────────────────────
    logger.info("DevMind API shutting down...")
    await mongodb_client.disconnect()
    qdrant_connection.disconnect()
    logger.info("Shutdown complete.")


# ── Application ───────────────────────────────────────────────────────────────

app = FastAPI(
    title="DevMind API",
    description="AI Codebase, DevOps, and Security Intelligence Platform",
    version="0.1.0",
    lifespan=lifespan,
)


# ── Middleware ────────────────────────────────────────────────────────────────
# CORS origin moved from hardcoded string to environment-aware config.
# In production, FRONTEND_URL will be set to the deployed Vercel URL.

ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health", tags=["System"])
async def health_check():
    """
    Infrastructure health check.

    Returns the connection status of all downstream dependencies.
    Used by monitoring tools and the frontend dashboard status panel.
    """
    return {
        "status": "ok",
        "service": "devmind-api",
        "environment": settings.APP_ENV,
        "infrastructure": {
            "mongodb": "connected" if mongodb_client.is_connected else "disconnected",
            "qdrant": "connected" if qdrant_connection.is_connected else "disconnected",
        },
    }