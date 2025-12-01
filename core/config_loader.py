"""Configuration loader module.

Handles loading and parsing of HOCON configuration files and YAML specs.
Follows Single Responsibility Principle - only handles configuration loading.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from pyhocon import ConfigFactory, ConfigTree

logger = logging.getLogger(__name__)


@dataclass
class RetryConfig:
    """Retry configuration for API calls."""
    
    attempts: int = 5
    exp_base: int = 7
    initial_delay: int = 1
    http_status_codes: List[int] = field(default_factory=lambda: [429, 500, 503, 504])
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> RetryConfig:
        """Create RetryConfig from dictionary."""
        return cls(
            attempts=data.get("attempts", 5),
            exp_base=data.get("exp_base", 7),
            initial_delay=data.get("initial_delay", 1),
            http_status_codes=data.get("http_status_codes", [429, 500, 503, 504]),
        )


@dataclass
class ModelConfig:
    """Model configuration."""
    
    name: str = "gemini-3-pro-preview"
    retry: RetryConfig = field(default_factory=RetryConfig)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ModelConfig:
        """Create ModelConfig from dictionary."""
        retry_data = data.get("retry", {})
        return cls(
            name=data.get("name", "gemini-3-pro-preview"),
            retry=RetryConfig.from_dict(retry_data),
        )


@dataclass
class ToolDefinition:
    """Tool definition from configuration."""
    
    function: str
    description: str
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ToolDefinition:
        """Create ToolDefinition from dictionary."""
        return cls(
            function=data.get("function", ""),
            description=data.get("description", ""),
        )


@dataclass
class AgentToolSet:
    """Agent tool set mapping."""
    
    agent: str
    tools: List[str] = field(default_factory=list)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> AgentToolSet:
        """Create AgentToolSet from dictionary."""
        return cls(
            agent=data.get("agent", ""),
            tools=list(data.get("tools", [])),
        )


@dataclass
class AgentDefinition:
    """Agent definition from configuration."""
    
    name: str
    description: str
    instruction_file: str
    tools: str
    agent_type: str = "llm"
    sub_agents: List[str] = field(default_factory=list)
    is_root: bool = False
    output_key: Optional[str] = None  # Key to store agent output in session state
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> AgentDefinition:
        """Create AgentDefinition from dictionary."""
        return cls(
            name=data.get("name", ""),
            description=data.get("description", ""),
            instruction_file=data.get("instruction_file", ""),
            tools=data.get("tools", ""),
            agent_type=data.get("type", "llm"),
            sub_agents=list(data.get("sub_agents", [])),
            is_root=data.get("is_root", False),
            output_key=data.get("output_key"),
        )


@dataclass
class LoggingConfigData:
    """Logging configuration data."""
    
    filename: str = "agent_tester.log"
    level: str = "DEBUG"
    format: str = "%(filename)s:%(lineno)s %(levelname)s:%(message)s"
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> LoggingConfigData:
        """Create LoggingConfigData from dictionary."""
        return cls(
            filename=data.get("filename", "agent_tester.log"),
            level=data.get("level", "DEBUG"),
            format=data.get("format", "%(filename)s:%(lineno)s %(levelname)s:%(message)s"),
        )


@dataclass
class DirectoriesConfig:
    """Directories configuration."""
    
    test_outputs: str = "test_outputs"
    test_template: str = "test_template"
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> DirectoriesConfig:
        """Create DirectoriesConfig from dictionary."""
        return cls(
            test_outputs=data.get("test_outputs", "test_outputs"),
            test_template=data.get("test_template", "test_template"),
        )


@dataclass
class ApiConfig:
    """API configuration."""
    
    base_url: str = "https://stage.checkout.ingka.com"
    retail_id: str = "se"
    api_version: str = "v1proto"
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> ApiConfig:
        """Create ApiConfig from dictionary."""
        return cls(
            base_url=data.get("base_url", "https://stage.checkout.ingka.com"),
            retail_id=data.get("retail_id", "se"),
            api_version=data.get("api_version", "v1proto"),
        )


@dataclass
class AgentConfig:
    """Complete agent configuration."""
    
    model: ModelConfig
    tools: List[ToolDefinition]
    agent_tool_sets: List[AgentToolSet]
    agents: List[AgentDefinition]
    logging: LoggingConfigData
    directories: DirectoriesConfig
    api: ApiConfig = field(default_factory=ApiConfig)
    
    def get_root_agent(self) -> Optional[AgentDefinition]:
        """Get the root agent definition."""
        for agent in self.agents:
            if agent.is_root:
                return agent
        return None
    
    def get_agent_by_name(self, name: str) -> Optional[AgentDefinition]:
        """Get agent definition by name."""
        for agent in self.agents:
            if agent.name == name:
                return agent
        return None
    
    def get_tool_set(self, agent_type: str) -> Optional[AgentToolSet]:
        """Get tool set for an agent type."""
        for tool_set in self.agent_tool_sets:
            if tool_set.agent == agent_type:
                return tool_set
        return None
    
    def get_tool_definition(self, function_name: str) -> Optional[ToolDefinition]:
        """Get tool definition by function name."""
        for tool in self.tools:
            if tool.function == function_name:
                return tool
        return None


class ConfigLoader:
    """Loads and parses configuration files.
    
    This class is responsible for loading HOCON configuration files,
    YAML OpenAPI specs, and other configuration resources.
    """
    
    def __init__(self, base_dir: Optional[Path] = None):
        """Initialize the configuration loader.
        
        Args:
            base_dir: Base directory for configuration files.
                     Defaults to the parent directory of this module.
        """
        self._base_dir = base_dir or Path(__file__).parent.parent
        self._config_cache: Dict[str, Any] = {}
    
    @property
    def base_dir(self) -> Path:
        """Get the base directory."""
        return self._base_dir
    
    @property
    def config_path(self) -> Path:
        """Get the config path."""
        return self._base_dir / "agent_config.conf"
    
    @property
    def api_spec_path(self) -> Path:
        """Get the API spec path."""
        return self._base_dir / "checkout_api.yaml"
    
    @property
    def instructions_dir(self) -> Path:
        """Get the instructions directory."""
        return self._base_dir / "instructions"
    
    @property
    def http_files_dir(self) -> Path:
        """Get the HTTP files directory."""
        return self._base_dir / "http"
    
    @property
    def test_outputs_dir(self) -> Path:
        """Get the test outputs directory."""
        return self._base_dir / "test_outputs"
    
    @property
    def test_template_dir(self) -> Path:
        """Get the test template directory."""
        return self._base_dir / "test_template"
    
    def load_agent_config(self) -> AgentConfig:
        """Load the complete agent configuration.
        
        Returns:
            AgentConfig object with all configuration data.
            
        Raises:
            FileNotFoundError: If config file doesn't exist.
            ValueError: If config file is invalid.
        """
        if "agent_config" in self._config_cache:
            return self._config_cache["agent_config"]
        
        try:
            raw_config = ConfigFactory.parse_file(str(self.config_path))
            config_dict = self._config_tree_to_dict(raw_config)
            
            agent_config = AgentConfig(
                model=ModelConfig.from_dict(config_dict.get("model", {})),
                tools=[
                    ToolDefinition.from_dict(t) 
                    for t in config_dict.get("tools", [])
                ],
                agent_tool_sets=[
                    AgentToolSet.from_dict(s) 
                    for s in config_dict.get("agent_tool_sets", [])
                ],
                agents=[
                    AgentDefinition.from_dict(a) 
                    for a in config_dict.get("agents", [])
                ],
                logging=LoggingConfigData.from_dict(config_dict.get("logging", {})),
                directories=DirectoriesConfig.from_dict(config_dict.get("directories", {})),
                api=ApiConfig.from_dict(config_dict.get("api", {})),
            )
            
            self._config_cache["agent_config"] = agent_config
            logger.info("✅ Loaded agent configuration from %s", self.config_path)
            return agent_config
            
        except FileNotFoundError:
            logger.error("❌ Config file not found: %s", self.config_path)
            raise
        except Exception as e:
            logger.error("❌ Failed to load agent config: %s", e)
            raise ValueError(f"Failed to parse config file: {e}") from e
    
    def load_openapi_spec(self) -> Dict[str, Any]:
        """Load the OpenAPI specification.
        
        Returns:
            Dictionary containing the OpenAPI spec.
        """
        if "openapi_spec" in self._config_cache:
            return self._config_cache["openapi_spec"]
        
        try:
            with open(self.api_spec_path, "r") as f:
                spec = yaml.safe_load(f)
            
            if not isinstance(spec, dict):
                logger.warning("OpenAPI spec is not a dict, got %s", type(spec))
                return {}
            
            self._config_cache["openapi_spec"] = spec
            logger.info("✅ Loaded OpenAPI spec: %d chars", len(str(spec)))
            return spec
            
        except FileNotFoundError:
            logger.error("❌ OpenAPI spec not found: %s", self.api_spec_path)
            return {}
        except Exception as e:
            logger.error("❌ Failed to load OpenAPI spec: %s", e)
            return {}
    
    def load_instruction(self, instruction_file: str) -> str:
        """Load an instruction file.
        
        Args:
            instruction_file: Relative path to the instruction file.
            
        Returns:
            Contents of the instruction file.
        """
        cache_key = f"instruction:{instruction_file}"
        if cache_key in self._config_cache:
            return self._config_cache[cache_key]
        
        try:
            instruction_path = self._base_dir / instruction_file
            with open(instruction_path, "r") as f:
                content = f.read()
            
            self._config_cache[cache_key] = content
            logger.info("✅ Loaded instruction: %s (%d chars)", instruction_file, len(content))
            return content
            
        except Exception as e:
            logger.error("❌ Failed to load instruction %s: %s", instruction_file, e)
            return ""
    
    def load_reference_template(self) -> str:
        """Load the reference template for Karate features.
        
        Returns:
            Contents of the reference template.
        """
        template_path = self.test_template_dir / "checkout_complete_reference.feature"
        
        if "reference_template" in self._config_cache:
            return self._config_cache["reference_template"]
        
        try:
            with open(template_path, "r") as f:
                content = f.read()
            
            self._config_cache["reference_template"] = content
            logger.info("✅ Loaded reference template: %d chars", len(content))
            return content
            
        except Exception as e:
            logger.error("❌ Failed to load reference template: %s", e)
            return ""
    
    def load_http_examples(self) -> str:
        """Load HTTP examples from file.
        
        Returns:
            Contents of HTTP examples file.
        """
        examples_path = self._base_dir / "HTTP_EXAMPLES.txt"
        
        if "http_examples" in self._config_cache:
            return self._config_cache["http_examples"]
        
        try:
            with open(examples_path, "r") as f:
                content = f.read()
            
            self._config_cache["http_examples"] = content
            logger.info("✅ Loaded HTTP examples: %d chars", len(content))
            return content
            
        except Exception as e:
            logger.error("❌ Failed to load HTTP examples: %s", e)
            return ""
    
    def _config_tree_to_dict(self, config: ConfigTree) -> Dict[str, Any]:
        """Convert ConfigTree to a regular dictionary recursively.
        
        Args:
            config: ConfigTree object to convert.
            
        Returns:
            Regular Python dictionary.
        """
        result = {}
        for key in config.keys():
            value = config[key]
            if isinstance(value, ConfigTree):
                result[key] = self._config_tree_to_dict(value)
            elif isinstance(value, list):
                result[key] = [
                    self._config_tree_to_dict(item) if isinstance(item, ConfigTree) else item
                    for item in value
                ]
            else:
                result[key] = value
        return result
    
    def clear_cache(self) -> None:
        """Clear the configuration cache."""
        self._config_cache.clear()
        logger.debug("Configuration cache cleared")
