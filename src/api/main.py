"""
FastAPI application factory and setup.

Configures app, middleware, error handlers, and startup/shutdown events.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routes import router as laptops_router
from src.api.schemas import HealthResponse
from src.config import Config
from src.database.connection import DatabaseManager
from src.exceptions import ScraperException


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage app lifecycle.

    Handles startup and shutdown events.
    """
    # Startup
    db_manager = DatabaseManager()
    try:
        await db_manager.connect()
        print("[v0] FastAPI started with database connection")
    except Exception as error:
        print(f"[v0] Failed to connect to database: {str(error)}")
        raise

    yield

    # Shutdown
    try:
        await db_manager.disconnect()
        print("[v0] FastAPI shutdown with database disconnection")
    except Exception as error:
        print(f"[v0] Error during shutdown: {str(error)}")


app = FastAPI(
    title="Trendyol Laptops API",
    description="API for querying scraped laptop data from Trendyol",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns application and database status.
    """
    try:
        db_manager = DatabaseManager()
        # Try to access database
        _ = db_manager.db
        db_status = "healthy"
    except Exception as error:
        db_status = f"unhealthy: {str(error)}"

    return HealthResponse(
        status="operational",
        database=db_status,
        message="Trendyol Laptops API is running",
    )


# Include routers
app.include_router(laptops_router)


# Error handlers
@app.exception_handler(ScraperException)
async def scraper_exception_handler(request, exc: ScraperException):
    """Handle custom scraper exceptions."""
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)},
    )


@app.get("/")
async def root():
    """Root endpoint with API documentation."""
    return {
        "name": "Trendyol Laptops Scraper API",
        "version": "1.0.0",
        "documentation": "/docs",
        "openapi_schema": "/openapi.json",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level=Config.LOG_LEVEL.lower(),
    )
