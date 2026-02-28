import logging
import sys
from pythonjsonlogger import jsonlogger
from app.core.config import config

def setup_logger() -> logging.Logger:
    logger = logging.getLogger("mergesafe")
    
    # Avoid duplicate logs if already configured
    if logger.hasHandlers():
        logger.handlers.clear()
        
    logger.setLevel(getattr(logging, config.LOG_LEVEL.upper(), logging.INFO))
    
    logHandler = logging.StreamHandler(sys.stdout)
    formatter = jsonlogger.JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(module)s %(funcName)s %(message)s"
    )
    logHandler.setFormatter(formatter)
    logger.addHandler(logHandler)
    
    # Prevent propagation to the root logger
    logger.propagate = False
    return logger

logger = setup_logger()
