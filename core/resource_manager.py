"""Resource manager module.

Handles initialization and management of all resources needed by the agent.
Follows the Facade pattern to provide a simple interface for resource management.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from .config_loader import AgentConfig, ConfigLoader
from .logging_config import LoggingConfig

logger = logging.getLogger(__name__)


class ResourceManager:
    """Manages all resources needed by the agent framework.
    
    This class acts as a facade for:
    - Configuration loading
    - Directory initialization
    - Tool module configuration
    - Resource state management
    
    It follows the Dependency Injection pattern by accepting a ConfigLoader.
    """
    
    def __init__(
        self,
        config_loader: Optional[ConfigLoader] = None,
        base_dir: Optional[Path] = None,
    ):
        """Initialize the resource manager.
        
        Args:
            config_loader: Configuration loader instance.
            base_dir: Base directory for resources.
        """
        self._base_dir = base_dir or Path(__file__).parent.parent
        self._config_loader = config_loader or ConfigLoader(self._base_dir)
        self._initialized = False
        
        # Cached resources
        self._agent_config: Optional[AgentConfig] = None
        self._openapi_spec: Optional[Dict[str, Any]] = None
        self._http_examples: Optional[str] = None
        self._reference_template: Optional[str] = None
        self._logger: Optional[logging.Logger] = None
    
    @property
    def base_dir(self) -> Path:
        """Get the base directory."""
        return self._base_dir
    
    @property
    def config_loader(self) -> ConfigLoader:
        """Get the configuration loader."""
        return self._config_loader
    
    @property
    def agent_config(self) -> Optional[AgentConfig]:
        """Get the loaded agent configuration."""
        return self._agent_config
    
    @property
    def openapi_spec(self) -> Optional[Dict[str, Any]]:
        """Get the loaded OpenAPI specification."""
        return self._openapi_spec
    
    @property
    def http_examples(self) -> Optional[str]:
        """Get the loaded HTTP examples."""
        return self._http_examples
    
    @property
    def reference_template(self) -> Optional[str]:
        """Get the loaded reference template."""
        return self._reference_template
    
    @property
    def is_initialized(self) -> bool:
        """Check if resources are initialized."""
        return self._initialized
    
    def initialize(self) -> Tuple[Dict[str, Any], str, AgentConfig, logging.Logger]:
        """Initialize all resources.
        
        This method:
        1. Validates the API key
        2. Sets up logging
        3. Ensures directories exist
        4. Loads all configuration and resources
        5. Configures tool modules
        
        Returns:
            Tuple of (openapi_spec, http_examples, agent_config, logger)
            
        Raises:
            ValueError: If Google API key is not configured.
        """
        if self._initialized:
            return (
                self._openapi_spec or {},
                self._http_examples or "",
                self._agent_config or AgentConfig(
                    model=None, tools=[], agent_tool_sets=[], 
                    agents=[], logging=None, directories=None
                ),
                self._logger or logging.getLogger(__name__),
            )
        
        # Validate and set API key
        self._setup_api_key()
        
        # Load agent configuration first (needed for logging config)
        self._agent_config = self._config_loader.load_agent_config()
        
        # Setup logging
        logging_config = LoggingConfig(
            config=self._agent_config.logging,
            base_dir=self._base_dir,
        )
        self._logger = logging_config.setup()
        
        # Ensure directories exist
        self._ensure_directories()
        
        # Load resources
        self._openapi_spec = self._config_loader.load_openapi_spec()
        self._http_examples = self._config_loader.load_http_examples()
        self._reference_template = self._config_loader.load_reference_template()
        
        # Configure tool modules
        self._configure_tool_modules()
        
        # Log resource status
        self._log_resource_status()
        
        self._initialized = True
        
        return (
            self._openapi_spec or {},
            self._http_examples or "",
            self._agent_config,
            self._logger,
        )
    
    def _setup_api_key(self) -> str:
        """Set up and validate Google API key.
        
        Returns:
            The API key.
            
        Raises:
            ValueError: If no API key is found.
        """
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_AI_API_KEY")
        
        if not api_key:
            raise ValueError(
                "Google API key not found. Please set GOOGLE_API_KEY or "
                "GOOGLE_AI_API_KEY environment variable."
            )
        
        # Ensure GOOGLE_API_KEY is set for the SDK
        if not os.getenv("GOOGLE_API_KEY"):
            os.environ["GOOGLE_API_KEY"] = api_key
        
        return api_key
    
    def _ensure_directories(self) -> None:
        """Ensure all required directories exist."""
        directories = [
            self._config_loader.test_outputs_dir,
            self._config_loader.test_template_dir,
            self._config_loader.instructions_dir,
        ]
        
        for directory in directories:
            directory.mkdir(exist_ok=True)
            logger.info("✅ Ensured directory exists: %s", directory)
    
    def _configure_tool_modules(self) -> None:
        """Configure tool modules with loaded resources."""
        try:
            # Import tool modules
            from ..tools.openapi_tools import set_openapi_spec
            from ..tools.http_tools import set_http_examples, set_http_files_dir
            from ..tools.karate_tools import set_test_outputs_dir
        except ImportError:
            # Fallback for non-package imports
            from tools.openapi_tools import set_openapi_spec
            from tools.http_tools import set_http_examples, set_http_files_dir
            from tools.karate_tools import set_test_outputs_dir
        
        # Set module-level variables in tools
        if self._openapi_spec:
            set_openapi_spec(self._openapi_spec)
        
        if self._http_examples:
            set_http_examples(self._http_examples)
        
        set_http_files_dir(self._config_loader.http_files_dir)
        set_test_outputs_dir(self._config_loader.test_outputs_dir)
    
    def _log_resource_status(self) -> None:
        """Log the status of loaded resources."""
        if self._openapi_spec:
            logger.info("✅ OpenAPI spec loaded successfully")
            print("✅ Loaded Checkout API OpenAPI spec")
        else:
            logger.warning("⚠️ OpenAPI spec not loaded")
            print("⚠️ OpenAPI spec not found")
        
        if self._http_examples:
            logger.info("✅ Loaded HTTP examples (%d chars)", len(self._http_examples))
            print(f"✅ Loaded HTTP request examples ({len(self._http_examples)} characters)")
        else:
            logger.warning("⚠️ HTTP examples not loaded")
            print("⚠️ No HTTP examples loaded")
        
        http_files_dir = self._config_loader.http_files_dir
        if http_files_dir.exists():
            http_file_count = len(list(http_files_dir.rglob("*.http")))
            logger.info("✅ HTTP files directory: %s (%d files)", http_files_dir, http_file_count)
            print(f"✅ Found {http_file_count} .http example files in {http_files_dir.name}/")
        
        if self._agent_config:
            logger.info("✅ Loaded agent configuration")
            print("✅ Loaded agent configuration from agent_config.conf")
        else:
            logger.warning("⚠️ Agent config not loaded, using defaults")
        
        if self._reference_template:
            logger.info("✅ Loaded reference template (%d chars)", len(self._reference_template))
            print(f"✅ Loaded reference template ({len(self._reference_template)} characters)")
        else:
            logger.warning("⚠️ Reference template not loaded")
            print("⚠️ Reference template not found - agent may generate incorrect patterns")
    
    def get_instruction(self, instruction_file: str) -> str:
        """Load an instruction file.
        
        Args:
            instruction_file: Relative path to the instruction file.
            
        Returns:
            Contents of the instruction file.
        """
        return self._config_loader.load_instruction(instruction_file)
    
    def reload(self) -> None:
        """Reload all resources."""
        self._config_loader.clear_cache()
        self._initialized = False
        self._agent_config = None
        self._openapi_spec = None
        self._http_examples = None
        self._reference_template = None
        self.initialize()
