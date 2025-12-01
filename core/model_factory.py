"""Model factory module.

Handles dynamic instantiation of LLM models using reflection.
Follows the Factory pattern for model creation.
"""

from __future__ import annotations

import importlib
import logging
from typing import Any, Optional, Type

from google.adk.models.google_llm import Gemini
from google.genai import types

from .config_loader import ModelConfig, RetryConfig

logger = logging.getLogger(__name__)


class ModelFactory:
    """Factory for creating LLM model instances.
    
    This class uses reflection to dynamically instantiate model classes
    based on configuration strings, allowing flexible model selection.
    """
    
    @staticmethod
    def create_retry_options(retry_config: RetryConfig) -> types.HttpRetryOptions:
        """Create HTTP retry options from configuration.
        
        Args:
            retry_config: Retry configuration.
            
        Returns:
            HttpRetryOptions instance.
        """
        return types.HttpRetryOptions(
            attempts=retry_config.attempts,
            exp_base=retry_config.exp_base,
            initial_delay=retry_config.initial_delay,
            http_status_codes=retry_config.http_status_codes,
        )
    
    @classmethod
    def create_model(
        cls,
        model_config: ModelConfig,
        retry_options: Optional[types.HttpRetryOptions] = None,
    ) -> Any:
        """Create an LLM model instance from configuration.
        
        Args:
            model_config: Model configuration.
            retry_options: Optional retry options (created from config if not provided).
            
        Returns:
            Instantiated model object.
            
        Examples:
            - "gemini-3-pro-preview" -> Gemini(model="gemini-3-pro-preview")
            - "google.adk.models.google_llm.Gemini:gemini-3-pro-preview" -> full path
        """
        if retry_options is None:
            retry_options = cls.create_retry_options(model_config.retry)
        
        return cls.create_from_string(model_config.name, retry_options)
    
    @classmethod
    def create_from_string(
        cls,
        model_string: str,
        retry_options: types.HttpRetryOptions,
    ) -> Any:
        """Create a model from a configuration string.
        
        Args:
            model_string: Model configuration string. Can be:
                - Just a model name: "gemini-3-pro-preview"
                - Full qualified path: "module.ClassName:model_name"
            retry_options: Retry options for the model.
            
        Returns:
            Instantiated model object.
        """
        # Default to Gemini if only model name provided
        if ":" not in model_string:
            logger.debug("Creating Gemini model: %s", model_string)
            return Gemini(model=model_string, retry_options=retry_options)
        
        # Parse module path and model name
        module_path, model_name = model_string.split(":", 1)
        module_name, class_name = module_path.rsplit(".", 1)
        
        # Dynamic import using reflection
        try:
            module = importlib.import_module(module_name)
            model_class = getattr(module, class_name)
            
            logger.debug(
                "Creating model %s.%s with name: %s",
                module_name, class_name, model_name
            )
            return model_class(model=model_name, retry_options=retry_options)
            
        except (ImportError, AttributeError) as e:
            logger.error("Failed to create model from '%s': %s", model_string, e)
            raise ValueError(f"Failed to create model: {e}") from e
    
    @classmethod
    def get_model_class(cls, model_string: str) -> Type[Any]:
        """Get the model class from a configuration string.
        
        Args:
            model_string: Model configuration string.
            
        Returns:
            Model class (not instantiated).
        """
        if ":" not in model_string:
            return Gemini
        
        module_path, _ = model_string.split(":", 1)
        module_name, class_name = module_path.rsplit(".", 1)
        
        module = importlib.import_module(module_name)
        return getattr(module, class_name)
