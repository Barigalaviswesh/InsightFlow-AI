import os
import logging
from logging.handlers import RotatingFileHandler
from uuid import uuid4
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

# Configure logs directory
LOGS_DIR = "backend/app/logs"
os.makedirs(LOGS_DIR, exist_ok=True)

# Logger configurations
logger = logging.getLogger("InsightFlowLogger")
logger.setLevel(logging.INFO)

# Formatter
log_formatter = logging.Formatter(
    "[%(asctime)s] [%(levelname)s] [CorrID: %(correlation_id)s] %(message)s"
)

# Filter to inject correlation ID
class CorrelationIdFilter(logging.Filter):
    def __init__(self):
        super().__init__()
        self.correlation_id = "N/A"

    def filter(self, record):
        record.correlation_id = getattr(record, "correlation_id", self.correlation_id)
        return True

corr_filter = CorrelationIdFilter()
logger.addFilter(corr_filter)

# Console Handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(log_formatter)
logger.addHandler(console_handler)

# Rotating File Handler
file_handler = RotatingFileHandler(
    os.path.join(LOGS_DIR, "app.log"),
    maxBytes=10 * 1024 * 1024,  # 10MB
    backupCount=5
)
file_handler.setFormatter(log_formatter)
logger.addHandler(file_handler)


# Correlation ID Middleware
class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Extract correlation ID from headers or generate a new one
        corr_id = request.headers.get("X-Correlation-ID") or str(uuid4())
        
        # Inject correlation ID into logger filter context dynamically
        corr_filter.correlation_id = corr_id
        
        # Log request details
        logger.info(f"Request started: {request.method} {request.url.path}")
        
        response = await call_next(request)
        
        # Attach to response header
        response.headers["X-Correlation-ID"] = corr_id
        
        logger.info(f"Request completed: {request.method} {request.url.path} - Status: {response.status_code}")
        
        # Reset filter correlation ID context
        corr_filter.correlation_id = "N/A"
        
        return response
