"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                           RESEARCH CELL - COMMAND CENTER                      ║
║                                                                               ║
║                        "In knowledge, there is power."                        ║
╚═══════════════════════════════════════════════════════════════════════════════╝
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import briefs, chat, export, research, search, topics
from db.init_db import init_database
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Initialize resources on startup, cleanup on shutdown."""
    # Startup
    await init_database()
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║  RESEARCH CELL - COMMAND CENTER ONLINE                           ║")
    print("║  Status: OPERATIONAL                                             ║")
    print(f"║  Environment: {settings.environment:<50} ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    yield
    # Shutdown
    print("║  RESEARCH CELL - COMMAND CENTER SHUTTING DOWN                    ║")


app = FastAPI(
    title="Research Cell",
    description="Autonomous intelligence gathering unit - Command Center API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(briefs.router, prefix="/api/briefs", tags=["briefs"])
app.include_router(topics.router, prefix="/api/topics", tags=["topics"])
app.include_router(search.router, prefix="/api/search", tags=["search"])
app.include_router(export.router, prefix="/api/export", tags=["export"])
app.include_router(chat.router, prefix="/ws", tags=["chat"])
app.include_router(research.router, prefix="/api/research", tags=["research"])


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint for container orchestration."""
    return {
        "status": "operational",
        "service": "research-cell-command-center",
        "codename": "THE CELL",
    }


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint with Cell identification."""
    return {
        "message": "Research Cell - Command Center",
        "status": "The Cell does not exist. But if it did, it would be operational.",
        "docs": "/docs",
    }
