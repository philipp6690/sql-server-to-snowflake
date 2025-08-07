import pytest
import logging
import os
from pathlib import Path
from utils.logger import ETLLogger

class TestLogger:
    """Test logging utilities."""
    
    def test_logger_setup(self, tmp_path):
        """Test logger configuration."""
        log_dir = tmp_path / "logs"
        logger = ETLLogger.setup_logger(
            name='test_logger',
            level=logging.DEBUG,
            log_dir=str(log_dir)
        )
        
        # Test logging
        logger.info("Test message")
        logger.debug("Debug message")
        
        # Verify log directory was created
        assert log_dir.exists()
        
        # Verify log file was created
        log_files = list(log_dir.glob("*.log"))
        assert len(log_files) == 1
        
        # Verify log content
        with open(log_files[0], 'r') as f:
            content = f.read()
            assert "Test message" in content
            assert "Debug message" in content
