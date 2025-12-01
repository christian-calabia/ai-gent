"""Checkout API Testing Agent - Main Entry Point.

This sophisticated agent is designed to test and chain Checkout API operations.
It dynamically generates API calls from OpenAPI spec, validates responses, and can
execute complex multi-step test scenarios.

Features:
- 🔍 OpenAPI spec parsing and understanding
- 🔗 Intelligent API call chaining
- ✅ Response validation and schema checking
- 🎯 Smart test scenario generation
- 📊 Detailed test reporting and analytics
- 🔄 Retry logic with exponential backoff
- 🎭 Mock data generation for testing

Architecture:
- Uses SOLID principles for clean, maintainable code
- Factory pattern for agent and model creation
- Facade pattern for resource management
- Strategy pattern for tool loading
- Dependency injection for testability
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional, Union

from dotenv import load_dotenv
from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.runners import InMemoryRunner
from google.adk.plugins.logging_plugin import LoggingPlugin

# Load environment variables early
load_dotenv()


class AgentApplication:
    """Main application class for the Checkout API Testing Agent.
    
    This class serves as the entry point and orchestrator for the agent framework.
    It follows the Application pattern, managing the lifecycle of all components.
    """
    
    def __init__(self, base_dir: Optional[Path] = None):
        """Initialize the application.
        
        Args:
            base_dir: Base directory for the application.
                     Defaults to the directory containing this file.
        """
        self._base_dir = base_dir or Path(__file__).parent
        self._logger: Optional[logging.Logger] = None
        self._root_agent: Optional[Union[LlmAgent, SequentialAgent]] = None
        self._runner: Optional[InMemoryRunner] = None
        self._initialized = False
    
    @property
    def root_agent(self) -> Optional[Union[LlmAgent, SequentialAgent]]:
        """Get the root agent."""
        return self._root_agent
    
    @property
    def runner(self) -> Optional[InMemoryRunner]:
        """Get the runner."""
        return self._runner
    
    @property
    def is_initialized(self) -> bool:
        """Check if the application is initialized."""
        return self._initialized
    
    def initialize(self) -> Union[LlmAgent, SequentialAgent]:
        """Initialize the application and create the agent.
        
        Returns:
            The root agent.
            
        Raises:
            ValueError: If initialization fails.
        """
        if self._initialized and self._root_agent is not None:
            return self._root_agent
        
        # Import core components - handle both package and standalone imports
        try:
            from .core import (
                ResourceManager,
                AgentFactory,
                StartupDisplay,
            )
            from .tools import get_api_endpoints
        except ImportError:
            from core import (
                ResourceManager,
                AgentFactory,
                StartupDisplay,
            )
            from tools import get_api_endpoints
        
        # Initialize resources
        resource_manager = ResourceManager(base_dir=self._base_dir)
        openapi_spec, http_examples, agent_config, logger = resource_manager.initialize()
        self._logger = logger
        
        # Create agents
        agent_factory = AgentFactory(resource_manager)
        self._root_agent = agent_factory.create_all_agents()
        
        # Create runner
        self._runner = InMemoryRunner(
            agent=self._root_agent,
            app_name="checkout_tester",
            plugins=[LoggingPlugin()],
        )
        
        # Display startup information
        startup_display = StartupDisplay()
        startup_display.print_startup_info(openapi_spec, get_api_endpoints)
        
        logger.info("Checkout API Testing Agent initialized successfully")
        
        self._initialized = True
        return self._root_agent
    
    def run(self) -> None:
        """Run the application (placeholder for future CLI support)."""
        if not self._initialized:
            self.initialize()
        print("Agent initialized. Use 'adk web' to start the web interface.")


# ============================================================================
# Module-level initialization for ADK compatibility
# ============================================================================

def _create_application() -> AgentApplication:
    """Create and initialize the application.
    
    This function is called when the module is imported to ensure
    the agent is available for ADK.
    
    Returns:
        Initialized application instance.
    """
    app = AgentApplication()
    app.initialize()
    return app


# Create application instance
_app = _create_application()

# Expose root_agent for ADK (required for 'adk web' command)
root_agent = _app.root_agent

# Expose runner for backward compatibility
runner = _app.runner


# ============================================================================
# Main entry point
# ============================================================================

def main() -> Union[LlmAgent, SequentialAgent]:
    """Main entry point for the agent.
    
    This function can be called directly to get the root agent,
    or the module can be run as a script.
    
    Returns:
        The root agent.
    """
    return _app.root_agent


if __name__ == "__main__":
    _app.run()
