"""Test scenario generation tools."""

import logging
import os
import re

logger = logging.getLogger(__name__)

# Path to the test scenarios markdown file
SCENARIOS_FILE = os.path.join(os.path.dirname(__file__), '..', 'instructions', 'test_scenarios.md')


def generate_test_scenario(scenario_type: str) -> str:
    """Generate a test scenario for the Checkout API.
    
    Reads scenario templates from instructions/test_scenarios.md file.
    
    Args:
        scenario_type: Type of scenario (e.g., "cart_flow", "checkout_flow", "customer_flow", "end_to_end")
        
    Returns:
        Detailed test scenario with steps
    """
    try:
        with open(SCENARIOS_FILE, 'r') as f:
            content = f.read()
        
        # Parse the markdown file to extract the specific scenario
        # Split by "---" to get sections, then find the one matching scenario_type
        sections = content.split('---')
        
        for section in sections:
            # Look for the scenario header (## scenario_type)
            header_pattern = rf'^## {re.escape(scenario_type)}\s*$'
            if re.search(header_pattern, section, re.MULTILINE):
                # Extract content after the header
                lines = section.strip().split('\n')
                # Skip the header line and return the rest
                scenario_content = '\n'.join(lines[1:]).strip()
                logger.info(f"Generated test scenario: {scenario_type}")
                return scenario_content
        
        # Scenario type not found
        logger.warning(f"Unknown scenario type: {scenario_type}")
        return f"Unknown scenario type: {scenario_type}. Available types: cart_flow, checkout_flow, customer_flow, end_to_end"
        
    except FileNotFoundError:
        logger.error(f"Scenarios file not found: {SCENARIOS_FILE}")
        return f"Error: Scenarios file not found at {SCENARIOS_FILE}"
    except Exception as e:
        logger.error(f"Error reading scenarios file: {e}")
        return f"Error reading scenarios: {str(e)}"
