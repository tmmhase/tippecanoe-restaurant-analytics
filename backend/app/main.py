"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api import analytics, inspections, predictions, restaurants, risk_scores, violations
from app.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler."""
    yield


app = FastAPI(
    title="Tippecanoe Restaurant Inspection Analytics API",
    description=(
        "REST API for Tippecanoe County restaurant health inspection data. "
        "Provides restaurant listings, inspection records, violation analytics, "
        "risk scores, and ML failure predictions."
    ),
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(restaurants.router)
app.include_router(inspections.router)
app.include_router(violations.router)
app.include_router(risk_scores.router)
app.include_router(predictions.router)
app.include_router(analytics.router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Health check endpoint for load balancers and Docker."""
    return {"status": "healthy", "version": __version__}
