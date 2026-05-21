# src/utils/logging_config.py
"""
Sets up structured logging using structlog for consistent, traceable log records 
across all agents and services.
"""

import structlog
from structlog import get_logger
import logging

def configure_logging(log_level: str = "INFO"):
    """
    Configures the global logger instance to use structlog with JSON formatting.
    The structured logs are vital for auditing agent interactions and token usage.
    """
    # Configure standard logging first
    logging.basicConfig(
        format="%(asctime)s %(name)s %(levelname)s %(message)s", 
        stream=sys.stdout,
        level=log_level
    )

    # Processors chain for structured logging (JSON output preferred in production)
    shared_processors = [
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    structlog.configure(
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
        level=logging.INFO,
        # Outputting JSON is best for machine reading in a containerized environment
        processors=[
            structlog.stdlib.deptree, 
            structlog.transports.HostColoredFormatter(), # Use this for console output visibility
            structlog.processors.JSONRenderer() 
        ]
    )

logger = get_logger(__name__)