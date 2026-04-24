"""
Advanced Logging System
Provides structured logging with color coding and JSON formatting
"""
import logging
import colorlog
from pythonjsonlogger import jsonlogger
from config.settings import settings
import sys


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter for structured logs"""
    
    def add_fields(self, log_record, record, message_dict):
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        log_record['level'] = record.levelname
        log_record['logger'] = record.name


def setup_logger(name: str) -> logging.Logger:
    """
    Setup logger with both console and file handlers
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, settings.LOG_LEVEL))
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Console Handler with colors
    console_handler = colorlog.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG if settings.DEBUG else logging.INFO)
    
    console_format = colorlog.ColoredFormatter(
        '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)
    
    # File Handler with JSON formatting
    file_handler = logging.FileHandler('logs/assistant.log')
    file_handler.setLevel(logging.INFO)
    json_format = CustomJsonFormatter('%(asctime)s %(name)s %(levelname)s %(message)s')
    file_handler.setFormatter(json_format)
    logger.addHandler(file_handler)
    
    return logger
