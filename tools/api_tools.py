"""API request execution tools."""

import httpx
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from .oauth_tools import get_oauth_token

# Import config loader to get base_url from agent_config.conf
try:
    from ..core import ConfigLoader
except ImportError:
    from core import ConfigLoader

logger = logging.getLogger(__name__)

# Load configuration
_config_loader = ConfigLoader(Path(__file__).parent.parent)
_agent_config = _config_loader.load_agent_config()


def make_api_request(
    endpoint: str,
    method: str = "POST",
    retail_id: str = "se",
    body_json: str = "",
    params_json: str = ""
) -> str:
    """Make an API request to the Checkout API.
    
    Automatically obtains OAuth bearer token for authentication.
    
    Args:
        endpoint: API endpoint path (e.g., "/cart/get_cart")
        method: HTTP method (default: POST, also supports GET, PUT, DELETE)
        retail_id: Retail ID (default: "se" for Sweden)
        body_json: Request body as JSON string for POST/PUT requests (empty for no body)
        params_json: Query parameters as JSON string (empty for no params)
        
    Returns:
        JSON response or error message
    """
    # Parse JSON strings to dicts
    body = None
    params = None
    auth_token_value: Optional[str] = None
    
    if body_json:
        try:
            body = json.loads(body_json)
        except json.JSONDecodeError as e:
            return json.dumps({"error": f"Invalid body_json: {str(e)}"}, indent=2)
    
    if params_json:
        try:
            params = json.loads(params_json)
        except json.JSONDecodeError as e:
            return json.dumps({"error": f"Invalid params_json: {str(e)}"}, indent=2)
    
    # Always get OAuth token
    auth_token_value = get_oauth_token()
    if not auth_token_value:
        return json.dumps({"error": "Failed to obtain OAuth token"}, indent=2)
    
    logger.info("✅ Using OAuth token for authentication")
    
    base_url = _agent_config.api.base_url
    
    # Construct full URL
    if not endpoint.startswith("/api/"):
        endpoint = f"/api/{retail_id}/v1proto/{endpoint.lstrip('/')}"
    else:
        endpoint = endpoint.replace("{retail_id}", retail_id)
    
    url = f"{base_url}{endpoint}"
    
    # Prepare headers
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Authorization": f"Bearer {auth_token_value}"
    }
    
    logger.info(f"📤 Making {method} request to {url}")
    logger.info(f"📋 Headers (full): {json.dumps(headers, indent=2)}")
    if body:
        logger.info(f"📦 Request Body: {json.dumps(body, indent=2)}")
    if params:
        logger.info(f"🔍 Query Params: {json.dumps(params, indent=2)}")
    
    try:
        with httpx.Client(http2=True, timeout=30.0) as client:
            response = client.request(
                method=method,
                url=url,
                headers=headers,
                json=body,
                params=params
            )
            
            result = {
                "status_code": response.status_code,
                "url": url,
                "method": method,
                "success": response.is_success,
                "http_version": str(response.http_version),
                "timestamp": datetime.now().isoformat()
            }
            
            try:
                result["response"] = response.json()
            except:
                result["response"] = response.text
            
            logger.info(f"Response: {response.status_code} (HTTP/{response.http_version})")
            return json.dumps(result, indent=2)
        
    except Exception as e:
        error_result = {
            "error": str(e),
            "url": url,
            "method": method,
            "timestamp": datetime.now().isoformat()
        }
        logger.error(f"API request failed: {e}")
        return json.dumps(error_result, indent=2)
