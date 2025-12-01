"""Response validation tools."""

import json
import logging
from typing import List

logger = logging.getLogger(__name__)


def validate_api_response(response_json: str, expected_fields: List[str]) -> str:
    """Validate an API response against expected fields.
    
    Args:
        response_json: JSON string response from API
        expected_fields: List of required fields to validate
        
    Returns:
        Validation result with details
    """
    try:
        response = json.loads(response_json)
        
        if "error" in response:
            return f"❌ API Error: {response['error']}"
        
        if not response.get("success"):
            return f"⚠️ API returned non-success status: {response.get('status_code')}"
        
        response_data = response.get("response", {})
        missing_fields = []
        found_fields = []
        
        for field in expected_fields:
            if field in response_data:
                found_fields.append(field)
            else:
                missing_fields.append(field)
        
        result = "✅ Validation Results:\n"
        result += f"Status Code: {response.get('status_code')}\n"
        result += f"Success: {response.get('success')}\n\n"
        
        if found_fields:
            result += f"✓ Found fields ({len(found_fields)}): {', '.join(found_fields)}\n"
        
        if missing_fields:
            result += f"✗ Missing fields ({len(missing_fields)}): {', '.join(missing_fields)}\n"
        
        if not missing_fields:
            result += "\n🎉 All expected fields present!"
        
        return result
        
    except Exception as e:
        return f"❌ Validation error: {str(e)}"
