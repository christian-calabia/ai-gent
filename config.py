"""Agent configuration module.

This module provides backward compatibility by wrapping the new core.config_loader module.
It maintains the same API as before while using the refactored implementation.

For new code, prefer importing directly from core:
    from core import ConfigLoader, AgentConfig
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

# Import from new core module - handle both package and standalone imports
try:
    from .core import ConfigLoader
except ImportError:
    from core import ConfigLoader

# Module-level paths for backward compatibility
AGENT_DIR = Path(__file__).parent
HTTP_EXAMPLES_PATH = AGENT_DIR / "HTTP_EXAMPLES.txt"
HTTP_FILES_DIR = AGENT_DIR / "http"
INSTRUCTIONS_PATH = AGENT_DIR / "AGENT_INSTRUCTIONS.md"
API_SPEC_PATH = AGENT_DIR / "checkout_api.yaml"
TEST_OUTPUTS_DIR = AGENT_DIR / "test_outputs"
TEST_TEMPLATE_DIR = AGENT_DIR / "test_template"
AGENT_CONFIG_PATH = AGENT_DIR / "agent_config.conf"
INSTRUCTIONS_DIR = AGENT_DIR / "instructions"

# Initialize config loader
_config_loader = ConfigLoader(AGENT_DIR)


def load_openapi_spec() -> Dict[str, Any]:
    """Load the OpenAPI specification from YAML file.
    
    Returns:
        Dictionary containing the OpenAPI spec
    """
    return _config_loader.load_openapi_spec()


def load_http_examples() -> str:
    """Load HTTP request examples from text file.
    
    Returns:
        String containing HTTP examples
    """
    return _config_loader.load_http_examples()


def load_instructions() -> str:
    """Load agent instructions from markdown file.
    
    Returns:
        String containing agent instructions
    """
    return _config_loader.load_instruction("AGENT_INSTRUCTIONS.md")


def load_reference_template() -> str:
    """Load the complete reference template from test_template directory.
    
    Returns:
        String containing the reference template feature file
    """
    return _config_loader.load_reference_template()


def load_agent_config() -> Dict[str, Any]:
    """Load agent configuration from HOCON file.
    
    Returns:
        Dictionary containing agent configuration
    """
    agent_config = _config_loader.load_agent_config()
    
    # Convert to dict format expected by old code
    return {
        "model": {
            "name": agent_config.model.name,
            "retry": {
                "attempts": agent_config.model.retry.attempts,
                "exp_base": agent_config.model.retry.exp_base,
                "initial_delay": agent_config.model.retry.initial_delay,
                "http_status_codes": agent_config.model.retry.http_status_codes,
            },
        },
        "tools": [
            {"function": t.function, "description": t.description}
            for t in agent_config.tools
        ],
        "agent_tool_sets": [
            {"agent": s.agent, "tools": s.tools}
            for s in agent_config.agent_tool_sets
        ],
        "agents": [
            {
                "name": a.name,
                "description": a.description,
                "instruction_file": a.instruction_file,
                "tools": a.tools,
                "type": a.agent_type,
                "sub_agents": a.sub_agents,
                "is_root": a.is_root,
            }
            for a in agent_config.agents
        ],
        "logging": {
            "filename": agent_config.logging.filename,
            "level": agent_config.logging.level,
            "format": agent_config.logging.format,
        },
        "directories": {
            "test_outputs": agent_config.directories.test_outputs,
            "test_template": agent_config.directories.test_template,
        },
    }


def load_agent_instruction(instruction_file: str) -> str:
    """Load agent instruction from markdown file.
    
    Args:
        instruction_file: Relative path to instruction file (e.g., 'instructions/root_agent.md')
        
    Returns:
        String containing agent instructions
    """
    return _config_loader.load_instruction(instruction_file)


def ensure_directories() -> None:
    """Ensure required directories exist."""
    TEST_OUTPUTS_DIR.mkdir(exist_ok=True)
    TEST_TEMPLATE_DIR.mkdir(exist_ok=True)
    INSTRUCTIONS_DIR.mkdir(exist_ok=True)
