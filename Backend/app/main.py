"""
FastAPI main application factory.
Sets up the app with all routes, middleware, and startup/shutdown events.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import events, todos, meals, auth
from app.core.config import get_settings
from app.core.database import init_db, close_db
from app.workers.scheduler import reminder_scheduler

logger = logging.getLogger(__name__)
settings = get_settings()

# Configure logging
logging.basicConfig(
    level=logging.INFO if not settings.DEBUG else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    FastAPI lifespan context manager.
    Handles startup and shutdown events.
    
    Reference: https://fastapi.tiangolo.com/advanced/events/
    """
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    
    # Initialize database
    await init_db()
    logger.info("Database initialized")
    
    # Start scheduler for reminders
    scheduler = reminder_scheduler.initialize()
    if scheduler:
        await reminder_scheduler.start_scheduler()
        logger.info("Reminder scheduler started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    await reminder_scheduler.shutdown_scheduler()
    await close_db()
    logger.info("Application shut down successfully")


def create_app() -> FastAPI:
    """
    Application factory function.
    Creates and configures the FastAPI application.
    
    Returns:
        Configured FastAPI instance
    """
    app = FastAPI(
        title=settings.APP_NAME,
        description="Backend service for managing events, reminders, todos, and meal plans",
        version=settings.APP_VERSION,
        docs_url="/docs" if settings.DEBUG else None,
        redoc_url="/redoc" if settings.DEBUG else None,
        lifespan=lifespan,
    )
    
    # CORS Middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include API routes
    app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
    app.include_router(events.router, prefix="/api/events", tags=["events"])
    app.include_router(todos.router, prefix="/api/todos", tags=["todos"])
    app.include_router(meals.router, prefix="/api/meals", tags=["meals"])
    
    # Health check endpoint
    @app.get("/health", tags=["health"])
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": settings.ENVIRONMENT,
        }
    
    # Root endpoint
    @app.get("/", tags=["root"])
    async def root():
        """Root endpoint."""
        return {
            "message": f"Welcome to {settings.APP_NAME}",
            "docs_url": "/docs" if settings.DEBUG else None,
            "version": settings.APP_VERSION,
        }
    
    logger.info("FastAPI app created successfully")
    return app


# Create the app instance
app = create_app()
