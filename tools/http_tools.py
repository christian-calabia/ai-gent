"""HTTP request examples tools."""

import logging
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

# Will be set by main agent.py
HTTP_EXAMPLES = ""
HTTP_FILES_DIR: Optional[Path] = None


def set_http_examples(examples: str):
    """Set the HTTP examples content."""
    global HTTP_EXAMPLES
    HTTP_EXAMPLES = examples


def set_http_files_dir(directory: Path):
    """Set the HTTP files directory."""
    global HTTP_FILES_DIR
    HTTP_FILES_DIR = directory


def load_all_http_files() -> Dict[str, str]:
    """Load all .http files from http-examples directory.
    
    Returns:
        Dictionary mapping file paths to their content
    """
    if not HTTP_FILES_DIR or not HTTP_FILES_DIR.exists():
        logger.warning("HTTP files directory not set or doesn't exist")
        return {}
    
    http_files = {}
    for http_file in HTTP_FILES_DIR.rglob("*.http"):
        try:
            with open(http_file, 'r', encoding='utf-8') as f:
                content = f.read()
                relative_path = http_file.relative_to(HTTP_FILES_DIR)
                http_files[str(relative_path)] = content
        except Exception as e:
            logger.error(f"Failed to read {http_file}: {e}")
    
    return http_files


def get_http_examples(query: str = "") -> str:
    """Get HTTP request examples for API endpoints from all .http files.
    
    This function reads all .http files from the http-examples directory and returns
    examples showing the correct URL format, required fields, and request structure.
    
    Args:
        query: Optional search query to filter examples (e.g., "cart", "checkout", "get-cart")
               Can be endpoint name, category (cart/checkout-session/customer), or operation
        
    Returns:
        HTTP examples showing correct request format with URLs, headers, and body structure
    """
    # Load all .http files
    http_files = load_all_http_files()
    
    if not http_files:
        # Fallback to old HTTP_EXAMPLES if available
        if HTTP_EXAMPLES:
            if not query:
                return f"📋 HTTP Request Examples (from HTTP_EXAMPLES.txt):\n\n{HTTP_EXAMPLES[:5000]}"
            else:
                query_lower = query.lower()
                if query_lower in HTTP_EXAMPLES.lower():
                    lines = [l for l in HTTP_EXAMPLES.split('\n') if query_lower in l.lower()]
                    return f"🔍 HTTP Examples matching '{query}':\n\n" + '\n'.join(lines[:100])
        
        return "❌ No HTTP examples found. Please ensure http-examples directory exists with .http files."
    
    if not query:
        # Return summary of all available examples
        result = f"📂 Found {len(http_files)} HTTP example file(s):\n\n"
        
        # Group by category
        categories = {}
        for filepath in sorted(http_files.keys()):
            category = filepath.split('/')[0] if '/' in filepath else 'root'
            if category not in categories:
                categories[category] = []
            categories[category].append(filepath)
        
        for category, files in categories.items():
            result += f"\n**{category.upper()}** ({len(files)} files):\n"
            for filepath in files[:5]:  # Show first 5 per category
                result += f"  - {filepath}\n"
            if len(files) > 5:
                result += f"  ... and {len(files) - 5} more\n"
        
        result += "\n💡 Use query parameter to see specific examples (e.g., 'get-cart', 'add-items', 'checkout-session')"
        return result
    
    # Filter examples by query
    query_lower = query.lower()
    matched_files = {}
    
    for filepath, content in http_files.items():
        # Match by filename or content
        if query_lower in filepath.lower() or query_lower in content.lower():
            matched_files[filepath] = content
    
    if not matched_files:
        return f"⚠️ No HTTP examples found matching '{query}'.\n\n" \
               f"Available categories: cart, checkout-session, customer, order-intent, delivery-availability\n" \
               f"Try queries like: 'get-cart', 'add-items', 'create-session', 'get-customer'"
    
    # Return matched examples with full content
    result = f"🔍 Found {len(matched_files)} HTTP example(s) matching '{query}':\n\n"
    result += "="*80 + "\n\n"
    
    for filepath, content in list(matched_files.items())[:5]:  # Show first 5 matches
        result += f"📄 **{filepath}**\n"
        result += "-"*80 + "\n"
        result += content
        result += "\n" + "="*80 + "\n\n"
    
    if len(matched_files) > 5:
        result += f"\n... and {len(matched_files) - 5} more matching files (refine query to see specific examples)\n"
    
    return result
