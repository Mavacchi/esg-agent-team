"""Entry point FastAPI application.

L'implementazione completa (routers, auth, RBAC, error handlers, observability)
verra' completata dal `backend-agent` durante la Fase 5 del workflow.
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from esg_emissions.config import settings

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Lifecycle hook: startup e shutdown."""
    logger.info("api.startup", api_prefix=settings.api_prefix, gwp_set=settings.default_gwp_set)
    yield
    logger.info("api.shutdown")


app = FastAPI(
    title="ESG Emissions API",
    description="API REST per inventario emissioni GHG (Scope 1, 2, 3) CSRD-ready",
    version="0.1.0",
    docs_url=f"{settings.api_prefix}/docs",
    openapi_url=f"{settings.api_prefix}/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # PUT/DELETE deliberatamente esclusi (append-only)
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    """Health check endpoint per k8s liveness/readiness probe."""
    return {"status": "ok", "service": "esg-emissions-api"}


@app.get(f"{settings.api_prefix}/info", tags=["meta"])
async def info() -> dict[str, str | int]:
    """Informazioni di configurazione dell'istanza."""
    return {
        "service": "esg-emissions-api",
        "version": "0.1.0",
        "gwp_set_default": settings.default_gwp_set,
        "boundary_default": settings.default_boundary,
        "reporting_year_default": settings.default_reporting_year,
    }


def run() -> None:
    """Entry point per `esg-api` CLI script."""
    import uvicorn

    uvicorn.run(
        "esg_emissions.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower(),
    )
