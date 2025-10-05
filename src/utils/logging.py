"""
Logging configuration for Ravenswood.
Provides structured logging with colors and file output.
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional

import structlog
from colorama import init, Fore, Style

# Initialize colorama for Windows compatibility
init(autoreset=True)


def setup_logging(log_level: Optional[str] = None) -> None:
    """
    Configure logging for the application.
    
    Args:
        log_level: Log level (DEBUG, INFO, WARNING, ERROR)
    """
    # Get log level from env or parameter
    if log_level is None:
        log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    
    # Create logs directory
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    # Generate log filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d')
    log_file = log_dir / f'ravenswood_{timestamp}.log'
    
    # Configure standard logging
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            ColoredRenderer() if sys.stdout.isatty() else structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


class ColoredRenderer:
    """Custom renderer with colors for terminal output."""
    
    COLORS = {
        'debug': Fore.CYAN,
        'info': Fore.GREEN,
        'warning': Fore.YELLOW,
        'error': Fore.RED,
        'critical': Fore.RED + Style.BRIGHT,
    }
    
    def __call__(self, logger, method_name, event_dict):
        """Render log event with colors."""
        level = event_dict.pop('level', 'info')
        timestamp = event_dict.pop('timestamp', '')
        logger_name = event_dict.pop('logger', '')
        event = event_dict.pop('event', '')
        
        # Format timestamp
        if timestamp:
            timestamp = f"{Style.DIM}[{timestamp}]{Style.RESET_ALL} "
        
        # Format logger name
        if logger_name:
            logger_name = f"{Style.DIM}{logger_name}{Style.RESET_ALL} "
        
        # Color by level
        color = self.COLORS.get(level, '')
        level_str = f"{color}[{level.upper():8}]{Style.RESET_ALL}"
        
        # Build message
        msg_parts = [timestamp, level_str, logger_name, event]
        
        # Add any extra fields
        if event_dict:
            extra = ' '.join(f"{k}={v}" for k, v in event_dict.items())
            msg_parts.append(f"{Style.DIM}{extra}{Style.RESET_ALL}")
        
        return ' '.join(msg_parts)


def get_logger(name: str):
    """
    Get a logger instance.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Structured logger
    """
    return structlog.get_logger(name)


# Initialize logging on module import
setup_logging()


if __name__ == '__main__':
    # Test logging
    logger = get_logger('test')
    
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    
    logger.info("Message with context", user="admin", action="test")
