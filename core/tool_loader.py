"""Tool loader module.

Handles dynamic loading of tools using reflection based on configuration.
Follows the Strategy pattern for tool loading.
"""

from __future__ import annotations

import importlib
import logging
from typing import Any, Callable, Dict, List, Optional

from .config_loader import AgentConfig, AgentToolSet, ToolDefinition

logger = logging.getLogger(__name__)


class ToolLoader:
    """Dynamically loads tool functions based on configuration.
    
    This class uses reflection to load tool functions from the tools module,
    allowing tool sets to be configured without code changes.
    """
    
    def __init__(
        self,
        agent_config: AgentConfig,
        package_name: str = "agent_tester",
    ):
        """Initialize the tool loader.
        
        Args:
            agent_config: Agent configuration containing tool definitions.
            package_name: Name of the package containing tools.
        """
        self._config = agent_config
        self._package_name = package_name
        self._tool_cache: Dict[str, Callable[..., Any]] = {}
    
    def load_tool(self, tool_name: str) -> Callable[..., Any]:
        """Load a single tool function by name.
        
        Args:
            tool_name: Name of the tool function to load.
            
        Returns:
            The tool function.
            
        Raises:
            ImportError: If the tool cannot be loaded.
        """
        # Check cache first
        if tool_name in self._tool_cache:
            return self._tool_cache[tool_name]
        
        # Verify tool exists in configuration
        tool_def = self._config.get_tool_definition(tool_name)
        if not tool_def:
            raise ImportError(f"Tool '{tool_name}' not found in configuration")
        
        # Try to import the tool - handle both package and standalone imports
        tools_module = None
        
        # First try package import
        try:
            tools_module = importlib.import_module(
                ".tools", 
                package=self._package_name
            )
        except ImportError:
            pass
        
        # Fallback to direct import
        if tools_module is None:
            try:
                tools_module = importlib.import_module("tools")
            except ImportError:
                pass
        
        if tools_module is None:
            raise ImportError(f"Failed to import tools module for '{tool_name}'")
        
        try:
            tool_function = getattr(tools_module, tool_name)
            
            # Cache the loaded function
            self._tool_cache[tool_name] = tool_function
            logger.debug("✅ Loaded tool: %s", tool_name)
            return tool_function
            
        except AttributeError as e:
            raise ImportError(f"Failed to load tool '{tool_name}': {e}") from e
    
    def load_tools_for_agent(self, agent_type: str) -> List[Callable[..., Any]]:
        """Load all tools for a specific agent type.
        
        Args:
            agent_type: Type of agent (e.g., 'spec_analyzer', 'root').
            
        Returns:
            List of tool functions.
            
        Raises:
            ValueError: If agent type is not recognized.
        """
        tool_set = self._config.get_tool_set(agent_type)
        
        if not tool_set:
            available_types = [ts.agent for ts in self._config.agent_tool_sets]
            raise ValueError(
                f"Unknown agent type: {agent_type}. "
                f"Valid types are: {', '.join(available_types)}"
            )
        
        tools = []
        for tool_name in tool_set.tools:
            try:
                tool_function = self.load_tool(tool_name)
                tools.append(tool_function)
            except ImportError as e:
                logger.warning("Could not load tool '%s': %s", tool_name, e)
                continue
        
        return tools
    
    def get_tool_description(self, tool_name: str) -> str:
        """Get the description for a tool.
        
        Args:
            tool_name: Name of the tool.
            
        Returns:
            Tool description or default message.
        """
        tool_def = self._config.get_tool_definition(tool_name)
        if tool_def:
            return tool_def.description
        return "No description available"
    
    def list_all_tools(self) -> Dict[str, str]:
        """List all available tools with descriptions.
        
        Returns:
            Dictionary mapping tool names to descriptions.
        """
        return {
            tool.function: tool.description
            for tool in self._config.tools
            if tool.function
        }
    
    def clear_cache(self) -> None:
        """Clear the tool cache."""
        self._tool_cache.clear()
        logger.debug("Tool cache cleared")
