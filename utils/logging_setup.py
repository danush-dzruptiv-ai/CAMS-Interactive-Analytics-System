"""
Logging configuration and setup for the CAMS B30 Analytics System.

Provides centralized logging configuration with file rotation,
different log levels, and structured formatting.
"""

import logging
import logging.handlers
import os
from typing import Dict, Any


def setup_logging(config: Dict[str, Any] = None) -> logging.Logger:
    """
    Set up logging configuration for the analytics system.
    
    Args:
        config: Logging configuration dictionary
        
    Returns:
        Configured logger instance
    """
    if config is None:
        config = {
            "level": "INFO",
            "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "file_path": "cams_b30_analytics.log",
            "max_file_size": "10MB",
            "backup_count": 5
        }
    
    # Create logger
    logger = logging.getLogger("cams_b30_analytics")
    logger.setLevel(getattr(logging, config.get("level", "INFO").upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(config.get("format"))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler with rotation
    log_file = config.get("file_path", "cams_b30_analytics.log")
    
    # Ensure log directory exists
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Parse max file size
    max_bytes = _parse_file_size(config.get("max_file_size", "10MB"))
    backup_count = config.get("backup_count", 5)
    
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(getattr(logging, config.get("level", "INFO").upper()))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


def _parse_file_size(size_str: str) -> int:
    """
    Parse file size string to bytes.
    
    Args:
        size_str: Size string like "10MB", "1GB", etc.
        
    Returns:
        Size in bytes
    """
    size_str = size_str.upper().strip()
    
    if size_str.endswith('KB'):
        return int(float(size_str[:-2]) * 1024)
    elif size_str.endswith('MB'):
        return int(float(size_str[:-2]) * 1024 * 1024)
    elif size_str.endswith('GB'):
        return int(float(size_str[:-2]) * 1024 * 1024 * 1024)
    else:
        # Assume bytes
        return int(size_str)


def get_logger(name: str = None) -> logging.Logger:
    """
    Get a logger instance for a specific module.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        Logger instance
    """
    if name:
        return logging.getLogger(f"cams_b30_analytics.{name}")
    else:
        return logging.getLogger("cams_b30_analytics")