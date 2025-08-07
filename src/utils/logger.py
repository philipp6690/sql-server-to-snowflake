"""Logging utilities for ETL pipeline."""

import logging
import sys
from datetime import datetime
from pathlib import Path

class ETLLogger:
    """Centralized logging configuration."""
    
    @staticmethod
    def setup_logger(
        name: str = 'etl_pipeline',
        level: int = logging.INFO,
        log_dir: str = 'logs'
    ) -> logging.Logger:
        """Set up and return a configured logger."""
        # Create log directory if it doesn't exist
        Path(log_dir).mkdir(exist_ok=True)
        
        # Create logger
        logger = logging.getLogger(name)
        logger.setLevel(level)
        
        # Remove existing handlers
        logger.handlers = []
        
        # Create formatters
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # File handler
        log_file = Path(log_dir) / f"etl_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        return logger
