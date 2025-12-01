"""Logging configuration module.

Handles setup and configuration of logging for the agent framework.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Optional

from .config_loader import LoggingConfigData


class LoggingConfig:
    """Configures logging for the agent framework.
    
    This class handles:
    - Log file cleanup
    - Logging configuration setup
    - Logger instance management
    """
    
    _instance: Optional[LoggingConfig] = None
    _logger: Optional[logging.Logger] = None
    
    def __new__(cls, *args, **kwargs) -> LoggingConfig:
        """Ensure singleton pattern for logging configuration."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(
        self,
        config: Optional[LoggingConfigData] = None,
        base_dir: Optional[Path] = None,
    ):
        """Initialize logging configuration.
        
        Args:
            config: Logging configuration data.
            base_dir: Base directory for log files.
        """
        # Avoid re-initialization
        if hasattr(self, "_initialized") and self._initialized:
            return
        
        self._config = config or LoggingConfigData()
        self._base_dir = base_dir or Path.cwd()
        self._initialized = False
    
    def setup(self, clean_existing: bool = True) -> logging.Logger:
        """Set up logging configuration.
        
        Args:
            clean_existing: Whether to remove existing log files.
            
        Returns:
            Configured logger instance.
        """
        if self._initialized and LoggingConfig._logger is not None:
            return LoggingConfig._logger
        
        if clean_existing:
            self._cleanup_logs()
        
        # Get log level
        level = getattr(logging, self._config.level.upper(), logging.DEBUG)
        
        # Configure logging
        logging.basicConfig(
            filename=str(self._base_dir / self._config.filename),
            level=level,
            format=self._config.format,
        )
        
        LoggingConfig._logger = logging.getLogger("agent_tester")
        self._initialized = True
        
        return LoggingConfig._logger
    
    def _cleanup_logs(self) -> None:
        """Clean up existing log files."""
        log_files = ["agent_tester.log", "logger.log"]
        
        for log_file in log_files:
            log_path = self._base_dir / log_file
            if log_path.exists():
                try:
                    os.remove(log_path)
                    print(f"🧹 Cleaned up {log_file}")
                except OSError as e:
                    print(f"⚠️ Could not remove {log_file}: {e}")
    
    @classmethod
    def get_logger(cls) -> logging.Logger:
        """Get the configured logger instance.
        
        Returns:
            Logger instance, or a new one if not configured.
        """
        if cls._logger is None:
            return logging.getLogger("agent_tester")
        return cls._logger
    
    @classmethod
    def reset(cls) -> None:
        """Reset the logging configuration singleton."""
        cls._instance = None
        cls._logger = None
