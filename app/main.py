from fastapi import FastAPI
from app.core.config import config
from app.core.logger import logger
from app.api.routes import health

def create_app() -> FastAPI:
    app = FastAPI(
        title=config.PROJECT_NAME,
        version="0.1.0",
        description="AI-powered GitHub Pull Request review bot."
    )
    
    app.include_router(health.router, prefix="/api/health", tags=["health"])
    
    @app.on_event("startup")
    async def startup_event():
        logger.info("Starting up MergeSafe application", extra={"env": config.ENVIRONMENT})

    @app.on_event("shutdown")
    async def shutdown_event():
        logger.info("Shutting down MergeSafe application")

    return app

app = create_app()
