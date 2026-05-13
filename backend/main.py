"""
FastAPI Application - Instagram AI SaaS Platform
Local Development Version
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from backend.config import settings
from backend.database import init_db
from backend.api import users, webhooks, conversations, automations, ai_prompts, chat, instagram_accounts
from backend.services.queue_service import queue_service
from loguru import logger
import sys

# Configure logging
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level=settings.log_level
)

if settings.log_file:
    logger.add(
        settings.log_file,
        rotation="10 MB",
        retention="7 days",
        level=settings.log_level
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting Instagram AI SaaS Platform...")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(f"Database: {settings.database_url.split('@')[1] if '@' in settings.database_url else 'local'}")
    logger.info(f"Redis: {settings.redis_url}")

    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")

    # Check Redis
    if queue_service.health_check():
        logger.info("Redis connection successful")
    else:
        logger.warning("Redis connection failed - workers may not work")

    yield

    # Shutdown
    logger.info("Shutting down Instagram AI SaaS Platform...")


# Create FastAPI app
app = FastAPI(
    title="Instagram AI SaaS Platform",
    description="Local Development - AI-powered Instagram automation",
    version="0.1.0-local",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    from datetime import datetime

    # Check database
    db_status = "connected"
    try:
        from backend.database import engine
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        db_status = "disconnected"

    # Check Redis
    redis_status = "connected" if queue_service.health_check() else "disconnected"

    return {
        "status": "running",
        "database": db_status,
        "redis": redis_status,
        "timestamp": datetime.utcnow().isoformat()
    }


# Mount API routes
app.include_router(users.router, prefix="/api/v1")
app.include_router(webhooks.router, prefix="/api/v1")
app.include_router(conversations.router, prefix="/api/v1")
app.include_router(automations.router, prefix="/api/v1")
app.include_router(ai_prompts.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
app.include_router(instagram_accounts.router, prefix="/api/v1")


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Instagram AI SaaS Platform",
        "version": "0.1.0-local",
        "docs": "/docs",
        "health": "/health"
    }


# Run with: uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000