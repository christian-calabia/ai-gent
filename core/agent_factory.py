"""Agent factory module.

Handles creation and configuration of agents based on configuration.
Follows the Factory and Builder patterns for agent creation.
"""

from __future__ import annotations

import logging
from typing import Any, Callable, Dict, List, Optional, Union

from google.adk.agents import LlmAgent, SequentialAgent
from google.genai import types

from .config_loader import AgentConfig, AgentDefinition
from .model_factory import ModelFactory
from .resource_manager import ResourceManager
from .tool_loader import ToolLoader

logger = logging.getLogger(__name__)


class AgentFactory:
    """Factory for creating agent instances from configuration.
    
    This class creates and wires up agents based on the configuration file,
    handling both LlmAgent and SequentialAgent types, as well as sub-agent
    relationships.
    """
    
    def __init__(
        self,
        resource_manager: ResourceManager,
        tool_loader: Optional[ToolLoader] = None,
    ):
        """Initialize the agent factory.
        
        Args:
            resource_manager: Resource manager for loading configurations.
            tool_loader: Optional tool loader (created if not provided).
        """
        self._resource_manager = resource_manager
        self._agent_config = resource_manager.agent_config
        
        if self._agent_config is None:
            raise ValueError("ResourceManager must be initialized before creating AgentFactory")
        
        self._tool_loader = tool_loader or ToolLoader(self._agent_config)
        self._retry_options: Optional[types.HttpRetryOptions] = None
        
        # Agent caches
        self._agents: Dict[str, Union[LlmAgent, SequentialAgent]] = {}
        self._agent_types: Dict[str, str] = {}
    
    @property
    def agents(self) -> Dict[str, Union[LlmAgent, SequentialAgent]]:
        """Get all created agents."""
        return self._agents.copy()
    
    def create_all_agents(
        self,
        model_name: Optional[str] = None,
    ) -> Union[LlmAgent, SequentialAgent]:
        """Create all agents defined in configuration.
        
        Args:
            model_name: Optional model name override.
            
        Returns:
            The root agent.
            
        Raises:
            ValueError: If no root agent is defined.
        """
        if self._agent_config is None:
            raise ValueError("Agent configuration not loaded")
        
        # Get model configuration
        model_config = self._agent_config.model
        if model_name:
            model_config.name = model_name
        
        # Create retry options
        self._retry_options = ModelFactory.create_retry_options(model_config.retry)
        
        # First pass: create all agents
        for agent_def in self._agent_config.agents:
            self._create_agent(agent_def, model_config)
        
        # Second pass: wire up sub-agents
        self._wire_sub_agents()
        
        # Find and return root agent
        root_agent_def = self._agent_config.get_root_agent()
        if not root_agent_def:
            raise ValueError(
                "No root agent defined in configuration. "
                "Please set 'is_root = true' for one agent in agent_config.conf"
            )
        
        root_agent = self._agents.get(root_agent_def.name)
        if root_agent is None:
            raise ValueError(f"Root agent '{root_agent_def.name}' was not created")
        
        return root_agent
    
    def _create_agent(
        self,
        agent_def: AgentDefinition,
        model_config: Any,
    ) -> Optional[Union[LlmAgent, SequentialAgent]]:
        """Create a single agent from definition.
        
        Args:
            agent_def: Agent definition.
            model_config: Model configuration.
            
        Returns:
            Created agent or None for SequentialAgent (created later).
        """
        if not agent_def.name:
            logger.warning("Skipping agent definition without name")
            return None
        
        # Store agent type for sub-agent wiring
        self._agent_types[agent_def.name] = agent_def.agent_type
        
        # Load instruction
        instruction = self._resource_manager.get_instruction(agent_def.instruction_file)
        
        if agent_def.agent_type == "sequential":
            # SequentialAgent placeholder - created after sub-agents are available
            self._agents[agent_def.name] = None  # type: ignore
            return None
        
        # Create LlmAgent
        tools = self._tool_loader.load_tools_for_agent(agent_def.tools)
        model = ModelFactory.create_model(model_config, self._retry_options)
        
        # Build agent kwargs
        agent_kwargs = {
            "model": model,
            "name": agent_def.name,
            "description": agent_def.description,
            "instruction": instruction,
            "tools": tools,
        }
        
        # Add output_key if defined - this allows agents to store their output
        # in session state for subsequent agents to access
        if agent_def.output_key:
            agent_kwargs["output_key"] = agent_def.output_key
            logger.info("Agent '%s' will store output in state key: %s", 
                       agent_def.name, agent_def.output_key)
        
        agent = LlmAgent(**agent_kwargs)
        
        self._agents[agent_def.name] = agent
        logger.info("✅ Created LlmAgent: %s", agent_def.name)
        
        return agent
    
    def _wire_sub_agents(self) -> None:
        """Wire up sub-agents for all agents that have them."""
        if self._agent_config is None:
            return
        
        for agent_def in self._agent_config.agents:
            if not agent_def.sub_agents:
                continue
            
            # Get sub-agent instances
            sub_agents = [
                self._agents[name]
                for name in agent_def.sub_agents
                if name in self._agents and self._agents[name] is not None
            ]
            
            if not sub_agents:
                continue
            
            agent_type = self._agent_types.get(agent_def.name, "llm")
            
            if agent_type == "sequential":
                # Create SequentialAgent with sub_agents
                sequential_agent = SequentialAgent(
                    name=agent_def.name,
                    description=agent_def.description,
                    sub_agents=sub_agents,
                )
                self._agents[agent_def.name] = sequential_agent
                
                logger.info(
                    "✅ Created SequentialAgent '%s' with %d sub-agents: %s",
                    agent_def.name, len(sub_agents), agent_def.sub_agents
                )
                print(
                    f"✅ SequentialAgent '{agent_def.name}' has "
                    f"{len(sub_agents)} sub-agents: {', '.join(agent_def.sub_agents)}"
                )
            else:
                # Wire up sub-agents for LlmAgent
                agent = self._agents.get(agent_def.name)
                if agent is not None:
                    agent.sub_agents = sub_agents
                    
                    logger.info(
                        "✅ Wired %d sub-agents to %s: %s",
                        len(sub_agents), agent_def.name, agent_def.sub_agents
                    )
                    print(
                        f"✅ Agent '{agent_def.name}' has "
                        f"{len(sub_agents)} sub-agents: {', '.join(agent_def.sub_agents)}"
                    )
    
    def get_agent(self, name: str) -> Optional[Union[LlmAgent, SequentialAgent]]:
        """Get an agent by name.
        
        Args:
            name: Agent name.
            
        Returns:
            Agent instance or None.
        """
        return self._agents.get(name)
    
    def reset(self) -> None:
        """Reset the factory, clearing all created agents."""
        self._agents.clear()
        self._agent_types.clear()
        self._retry_options = None
        self._tool_loader.clear_cache()
