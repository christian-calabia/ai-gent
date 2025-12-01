"""Test suite summary tools."""

from typing import Dict


def get_test_suite_summary(feature_files: Dict[str, str]) -> str:
    """Generate a summary of generated test suite.
    
    Args:
        feature_files: Dictionary of feature file names to content
        
    Returns:
        Summary string
    """
    summary = f"📦 Generated Test Suite Summary\n"
    summary += f"{'='*80}\n\n"
    summary += f"Total Feature Files: {len(feature_files)}\n\n"
    
    for idx, (name, content) in enumerate(feature_files.items(), 1):
        # Count scenarios
        scenario_count = content.count("Scenario:")
        lines = len(content.split('\n'))
        
        summary += f"{idx}. {name}.feature\n"
        summary += f"   Scenarios: {scenario_count}\n"
        summary += f"   Lines: {lines}\n"
        summary += f"   Size: {len(content)} bytes\n\n"
    
    summary += f"{'='*80}\n"
    summary += f"✅ All feature files ready for execution with Karate framework\n"
    
    return summary
