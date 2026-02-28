from fastapi import APIRouter
from app.core.logger import logger

router = APIRouter()

@router.get("/")
async def health_check():
    logger.debug("Health check accessed")
    return {"status": "ok", "service": "mergesafe"}
