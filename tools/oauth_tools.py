"""OAuth authentication tools."""

import httpx
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load environment variables from .env file
_env_path = Path(__file__).parent.parent / ".env"
load_dotenv(_env_path)

# OAuth Configuration from environment variables
OAUTH_CONFIG = {
    'token_url': os.getenv('OAUTH_TOKEN_URL', ''),
    'client_id': os.getenv('OAUTH_CLIENT_ID', ''),
    'client_secret': os.getenv('OAUTH_CLIENT_SECRET', ''),
    'scope': os.getenv('OAUTH_SCOPE', ''),
    'grant_type': os.getenv('OAUTH_GRANT_TYPE', 'client_credentials')
}

# Cache for OAuth token
_oauth_token_cache = {
    'token': None,
    'expires_at': None
}


def get_oauth_token() -> Optional[str]:
    """Get OAuth token for API authentication.
    
    Retrieves a new token if cache is empty or expired.
    Tokens are cached to avoid unnecessary auth requests.
    
    Returns:
        Bearer token string or None if authentication fails
    """
    global _oauth_token_cache
    
    # Check if we have a valid cached token
    if (_oauth_token_cache['token'] and 
        _oauth_token_cache['expires_at'] and 
        datetime.now().timestamp() < _oauth_token_cache['expires_at']):
        logger.debug("Using cached OAuth token")
        return _oauth_token_cache['token']
    
    # Request new token
    logger.info("Requesting new OAuth token")
    
    try:
        with httpx.Client(http2=True) as client:
            response = client.post(
                OAUTH_CONFIG['token_url'],
                headers={'Content-Type': 'application/x-www-form-urlencoded'},
                data={
                    'client_id': OAUTH_CONFIG['client_id'],
                    'client_secret': OAUTH_CONFIG['client_secret'],
                    'scope': OAUTH_CONFIG['scope'],
                    'grant_type': OAUTH_CONFIG['grant_type']
                },
                timeout=10
            )
            
            response.raise_for_status()
            token_data = response.json()
            
            access_token = token_data.get('access_token')
            expires_in = token_data.get('expires_in', 3600)
            
            # Cache the token (with 60s buffer before expiry)
            _oauth_token_cache['token'] = access_token
            _oauth_token_cache['expires_at'] = datetime.now().timestamp() + expires_in - 60
            
            logger.info(f"✅ OAuth token obtained (expires in {expires_in}s)")
            print(f"🔐 OAuth token obtained successfully (valid for {expires_in//60} minutes)")
            
            return access_token
        
    except Exception as e:
        logger.error(f"❌ OAuth token request failed: {e}")
        print(f"❌ Failed to get OAuth token: {e}")
        return None
