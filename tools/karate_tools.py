"""Karate framework test generation and management tools."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Will be set by main agent.py
TEST_OUTPUTS_DIR: Optional[Path] = None


def set_test_outputs_dir(directory: Path):
    """Set the test outputs directory."""
    global TEST_OUTPUTS_DIR
    TEST_OUTPUTS_DIR = directory


def generate_karate_feature(
    feature_name: str,
    feature_content: str,
    filename: Optional[str] = None
) -> str:
    """Save a complete Karate framework .feature file to the test_outputs directory.
    
    IMPORTANT: This function ONLY saves the content provided. It does NOT generate
    or modify the feature file content. The agent must provide the complete, properly
    formatted Karate feature file content.
    
    The agent is responsible for:
    - Reading the reference template from test_template/checkout_complete_reference.feature
    - Copying the Background section EXACTLY (especially OAuth and customer ID patterns)
    - Converting test execution data to Karate scenarios
    - Following all patterns from the reference template
    
    Args:
        feature_name: Name of the feature (used for filename if filename not provided)
        feature_content: Complete Karate .feature file content (must include Feature, Background, Scenarios)
        filename: Optional custom filename (without .feature extension)
        
    Returns:
        Success message with file path or error message
    """
    try:
        if not TEST_OUTPUTS_DIR:
            return "❌ Test outputs directory not configured"
        
        # Validate that content looks like a Karate feature file
        if not feature_content.strip().startswith('Feature:'):
            return "❌ Invalid feature content: Must start with 'Feature:'"
        
        if 'Background:' not in feature_content:
            return "⚠️ Warning: Feature file should include a Background section"
        
        # Generate filename
        if not filename:
            # Sanitize feature name for filename
            safe_name = "".join(c for c in feature_name if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_name = safe_name.replace(' ', '_').lower()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{safe_name}_{timestamp}"
        
        # Ensure .feature extension
        if not filename.endswith('.feature'):
            filename = f"{filename}.feature"
        
        filepath = TEST_OUTPUTS_DIR / filename
        
        # Save the feature file
        with open(filepath, 'w') as f:
            f.write(feature_content)
        
        file_size = filepath.stat().st_size
        logger.info(f"✅ Saved Karate feature: {filepath.name} ({file_size} bytes)")
        
        return f"✅ Karate feature file saved successfully!\n" \
               f"File: {filepath}\n" \
               f"Size: {file_size} bytes\n" \
               f"Location: {TEST_OUTPUTS_DIR}"
        
    except Exception as e:
        logger.error(f"Failed to save Karate feature: {e}")
        return f"❌ Failed to save Karate feature: {str(e)}"


def list_karate_features() -> str:
    """List all generated Karate .feature files in the test_outputs directory.
    
    Returns:
        List of available Karate feature files with metadata
    """
    try:
        if not TEST_OUTPUTS_DIR:
            return "❌ Test outputs directory not configured"
            
        feature_files = list(TEST_OUTPUTS_DIR.glob("*.feature"))
        
        if not feature_files:
            return "📂 No Karate feature files found in test_outputs directory yet.\nUse generate_karate_feature to create test files."
        
        result = f"📂 Found {len(feature_files)} Karate feature file(s):\n\n"
        
        for idx, filepath in enumerate(sorted(feature_files, key=lambda x: x.stat().st_mtime, reverse=True), 1):
            file_stat = filepath.stat()
            modified_time = datetime.fromtimestamp(file_stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            size_kb = file_stat.st_size / 1024
            
            result += f"{idx}. {filepath.name}\n"
            result += f"   Size: {size_kb:.2f} KB\n"
            result += f"   Modified: {modified_time}\n"
            result += f"   Path: {filepath}\n\n"
        
        return result
        
    except Exception as e:
        logger.error(f"Failed to list Karate features: {e}")
        return f"❌ Failed to list Karate features: {str(e)}"


def read_karate_feature(filename: str) -> str:
    """Read and return the content of a Karate .feature file.
    
    Special handling: If requesting 'test_template/checkout_complete_reference.feature',
    reads directly from the test_template directory.
    
    Args:
        filename: Name of the .feature file (with or without .feature extension)
                 Use 'test_template/checkout_complete_reference.feature' for reference template
        
    Returns:
        Content of the feature file
    """
    try:
        # Check if requesting the reference template
        if 'test_template/' in filename or 'checkout_complete_reference' in filename:
            # Read from test_template directory
            if TEST_OUTPUTS_DIR:
                template_dir = TEST_OUTPUTS_DIR.parent / 'test_template'
                template_file = template_dir / 'checkout_complete_reference.feature'
                
                if template_file.exists():
                    with open(template_file, 'r') as f:
                        content = f.read()
                    logger.info(f"📖 Read reference template from {template_file}")
                    return f"📄 Checkout Complete Reference Template:\n\n{content}"
                else:
                    return f"❌ Reference template not found at: {template_file}"
            else:
                return "❌ Test outputs directory not configured"
        
        if not TEST_OUTPUTS_DIR:
            return "❌ Test outputs directory not configured"
            
        # Add .feature extension if not present
        if not filename.endswith('.feature'):
            filename = f"{filename}.feature"
        
        # Try exact match first
        filepath = TEST_OUTPUTS_DIR / filename
        
        if not filepath.exists():
            # Try partial match
            matching_files = list(TEST_OUTPUTS_DIR.glob(f"*{filename}*"))
            if matching_files:
                filepath = matching_files[0]
            else:
                return f"❌ Feature file not found: {filename}\n\nAvailable files:\n{list_karate_features()}"
        
        with open(filepath, 'r') as f:
            content = f.read()
        
        logger.info(f"📖 Read Karate feature: {filepath.name}")
        return f"📄 Content of {filepath.name}:\n\n{content}"
        
    except Exception as e:
        logger.error(f"Failed to read Karate feature: {e}")
        return f"❌ Failed to read Karate feature: {str(e)}"


def update_karate_feature(filename: str, updated_content: str) -> str:
    """Update an existing Karate .feature file with new content.
    
    Args:
        filename: Name of the .feature file to update
        updated_content: New content for the feature file
        
    Returns:
        Success message with file path
    """
    try:
        if not TEST_OUTPUTS_DIR:
            return "❌ Test outputs directory not configured"
            
        # Add .feature extension if not present
        if not filename.endswith('.feature'):
            filename = f"{filename}.feature"
        
        # Try exact match first
        filepath = TEST_OUTPUTS_DIR / filename
        
        if not filepath.exists():
            # Try partial match
            matching_files = list(TEST_OUTPUTS_DIR.glob(f"*{filename}*"))
            if matching_files:
                filepath = matching_files[0]
            else:
                return f"❌ Feature file not found: {filename}\n\nAvailable files:\n{list_karate_features()}"
        
        # Backup the original file
        backup_path = filepath.with_suffix('.feature.bak')
        with open(filepath, 'r') as f:
            original_content = f.read()
        with open(backup_path, 'w') as f:
            f.write(original_content)
        
        # Write updated content
        with open(filepath, 'w') as f:
            f.write(updated_content)
        
        logger.info(f"✏️ Updated Karate feature: {filepath.name}")
        return f"✅ Updated feature file: {filepath}\n" \
               f"Backup saved to: {backup_path}\n" \
               f"New size: {filepath.stat().st_size} bytes"
        
    except Exception as e:
        logger.error(f"Failed to update Karate feature: {e}")
        return f"❌ Failed to update Karate feature: {str(e)}"


def save_test_result(test_name: str, test_data: str, format: str = "json") -> str:
    """Save test results to a file in the test_outputs directory.
    
    Files are organized into subdirectories by format:
    - test_outputs/json/ for JSON files
    - test_outputs/http/ for HTTP files
    - test_outputs/ for feature and text files
    
    Args:
        test_name: Name of the test (used for filename)
        test_data: Test data/results to save (JSON, text, HTTP, or Karate feature)
        format: Output format - "json", "txt", "http", or "feature" (Karate)
        
    Returns:
        Success message with file path
    """
    try:
        if not TEST_OUTPUTS_DIR:
            return "❌ Test outputs directory not configured"
            
        # Sanitize filename
        safe_name = "".join(c for c in test_name if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_name = safe_name.replace(' ', '_')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Determine file extension and subdirectory
        if format == "feature":
            extension = "feature"
            subdir = TEST_OUTPUTS_DIR  # Keep feature files in root
        elif format == "http":
            extension = "http"
            subdir = TEST_OUTPUTS_DIR / "http"
        elif format == "txt":
            extension = "txt"
            subdir = TEST_OUTPUTS_DIR  # Keep text files in root
        else:  # json
            extension = "json"
            subdir = TEST_OUTPUTS_DIR / "json"
        
        # Ensure subdirectory exists
        subdir.mkdir(parents=True, exist_ok=True)
        
        filename = f"{safe_name}_{timestamp}.{extension}"
        filepath = subdir / filename
        
        # Save based on format
        if format == "json":
            try:
                data = json.loads(test_data) if isinstance(test_data, str) else test_data
                with open(filepath, 'w') as f:
                    json.dump(data, f, indent=2)
            except:
                # Fall back to plain text if not JSON
                with open(filepath, 'w') as f:
                    f.write(test_data)
        else:
            # Save as plain text (for .feature, .http, or .txt files)
            with open(filepath, 'w') as f:
                f.write(test_data)
        
        logger.info(f"💾 Saved test result to {filepath}")
        return f"✅ Test result saved to: {filepath}\nFile size: {filepath.stat().st_size} bytes\nFormat: {format}"
        
    except Exception as e:
        logger.error(f"Failed to save test result: {e}")
        return f"❌ Failed to save test result: {str(e)}"
