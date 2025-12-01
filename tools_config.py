"""Tools configuration for Checkout API Testing Agent.

This module provides backward compatibility by wrapping the new core.tool_loader module.
It maintains the same API as before while using the refactored implementation.

For new code, prefer importing directly from core.tool_loader:
    from core import ToolLoader
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

# Import from new core module - handle both package and standalone imports
try:
    from .core import ConfigLoader, ToolLoader
except ImportError:
    from core import ConfigLoader, ToolLoader

# Initialize with default configuration
_config_loader = ConfigLoader(Path(__file__).parent)
_agent_config = _config_loader.load_agent_config()
_tool_loader = ToolLoader(_agent_config)


def get_tools_for_agent(agent_type: str) -> List[Any]:
    """Get tools for a specific agent type.
    
    This function is maintained for backward compatibility.
    
    Args:
        agent_type: One of 'spec_analyzer', 'test_executor', 'scenario_generator', or 'root'
        
    Returns:
        List of tool functions for the agent
        
    Raises:
        ValueError: If agent_type is not recognized
        ImportError: If tools cannot be loaded
    """
    return _tool_loader.load_tools_for_agent(agent_type)


def get_tool_description(tool_name: str) -> str:
    """Get description for a tool from config.
    
    Args:
        tool_name: Name of the tool function
        
    Returns:
        Description string or 'No description available'
    """
    return _tool_loader.get_tool_description(tool_name)


def list_all_tools() -> Dict[str, str]:
    """List all available tools with their descriptions from config.
    
    Returns:
        Dictionary mapping function names to descriptions
    """
    return _tool_loader.list_all_tools()
