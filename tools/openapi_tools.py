"""OpenAPI specification parsing tools using openapi-spec-validator."""

import logging
import json
from typing import Dict, Any, Optional, List, Set, Union

try:
    from openapi_spec_validator import validate_spec
    from openapi_spec_validator.readers import read_from_filename
    VALIDATOR_AVAILABLE = True
except ImportError:
    VALIDATOR_AVAILABLE = False
    logging.warning("openapi-spec-validator not installed. Install with: pip install openapi-spec-validator")

logger = logging.getLogger(__name__)

# Will be set by main agent.py
OPENAPI_SPEC = None

# Cache for parsed specification data
_SPEC_CACHE: Optional[Dict[str, Any]] = None
_SPEC_CACHE_HASH: Optional[int] = None


def set_openapi_spec(spec: Dict[str, Any]):
    """Set the OpenAPI specification."""
    global OPENAPI_SPEC, _SPEC_CACHE, _SPEC_CACHE_HASH
    OPENAPI_SPEC = spec
    # Clear cache when spec changes
    _SPEC_CACHE = None
    _SPEC_CACHE_HASH = None


def resolve_ref(ref: str, spec: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Resolve a $ref pointer in the OpenAPI spec.
    
    Args:
        ref: Reference string like "#/components/schemas/CartItem"
        spec: The OpenAPI specification
        
    Returns:
        The resolved schema object or None if not found
    """
    if not ref.startswith('#/'):
        return None
    
    parts = ref[2:].split('/')
    current = spec
    
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    
    return current


def generate_example_from_schema(schema: Dict[str, Any], spec: Dict[str, Any], 
                                  visited: Optional[Set[str]] = None, depth: int = 0) -> Any:
    """Generate an example value from an OpenAPI schema.
    
    Args:
        schema: The schema object
        spec: The full OpenAPI specification
        visited: Set of visited $ref to prevent infinite recursion
        depth: Current recursion depth
        
    Returns:
        An example value matching the schema
    """
    if visited is None:
        visited = set()
    
    # Prevent infinite recursion
    if depth > 10:
        return "..."
    
    # Handle $ref
    if '$ref' in schema:
        ref = schema['$ref']
        if ref in visited:
            return f"<circular: {ref.split('/')[-1]}>"
        
        visited.add(ref)
        resolved = resolve_ref(ref, spec)
        if resolved:
            return generate_example_from_schema(resolved, spec, visited, depth + 1)
        return None
    
    # Use example if provided
    if 'example' in schema:
        return schema['example']
    
    schema_type = schema.get('type')
    
    # Handle nullable
    if schema.get('nullable'):
        return None
    
    # Handle different types
    if schema_type == 'object':
        result = {}
        properties = schema.get('properties', {})
        required = schema.get('required', [])
        
        for prop_name, prop_schema in properties.items():
            # Only include required fields by default, or all if none specified
            if prop_name in required or not required:
                result[prop_name] = generate_example_from_schema(prop_schema, spec, visited.copy(), depth + 1)
        
        return result
    
    elif schema_type == 'array':
        items_schema = schema.get('items', {})
        example_item = generate_example_from_schema(items_schema, spec, visited.copy(), depth + 1)
        return [example_item] if example_item is not None else []
    
    elif schema_type == 'string':
        enum = schema.get('enum')
        if enum:
            return enum[0]
        return schema.get('default', 'string')
    
    elif schema_type == 'integer':
        return schema.get('default', 1)
    
    elif schema_type == 'number':
        return schema.get('default', 1.0)
    
    elif schema_type == 'boolean':
        return schema.get('default', True)
    
    # Handle anyOf, oneOf, allOf
    if 'anyOf' in schema:
        return generate_example_from_schema(schema['anyOf'][0], spec, visited, depth + 1)
    
    if 'oneOf' in schema:
        return generate_example_from_schema(schema['oneOf'][0], spec, visited, depth + 1)
    
    if 'allOf' in schema:
        # Merge all schemas
        merged = {}
        for subschema in schema['allOf']:
            example = generate_example_from_schema(subschema, spec, visited.copy(), depth + 1)
            if isinstance(example, dict):
                merged.update(example)
        return merged if merged else None
    
    return None


def get_request_body_example(endpoint_details: Dict[str, Any], spec: Dict[str, Any]) -> Optional[str]:
    """Generate an example request body from the endpoint details.
    
    Args:
        endpoint_details: The endpoint operation details
        spec: The full OpenAPI specification
        
    Returns:
        JSON string of the example request body
    """
    request_body = endpoint_details.get('requestBody', {})
    content = request_body.get('content', {})
    
    # Try application/json first
    json_content = content.get('application/json', {})
    schema = json_content.get('schema', {})
    
    if not schema:
        return None
    
    example = generate_example_from_schema(schema, spec)
    if example:
        return json.dumps(example, indent=2)
    
    return None


def get_api_endpoints() -> Dict[str, Any]:
    """Extract all API endpoints from the OpenAPI spec.
    
    Returns:
        Dictionary mapping endpoint paths to their operations and details
    """
    if not OPENAPI_SPEC:
        return {"error": "OpenAPI spec not loaded"}
    
    if not isinstance(OPENAPI_SPEC, dict):
        return {"error": f"OpenAPI spec is invalid type: {type(OPENAPI_SPEC)}"}
    
    endpoints = {}
    paths = OPENAPI_SPEC.get('paths', {})
    
    if not paths:
        return {"error": "No paths found in OpenAPI spec"}
    
    for path, methods in paths.items():
        endpoints[path] = {}
        for method, details in methods.items():
            if method in ['get', 'post', 'put', 'delete', 'patch']:
                endpoints[path][method.upper()] = {
                    'operationId': details.get('operationId', 'unknown'),
                    'summary': details.get('summary', ''),
                    'description': details.get('description', ''),
                    'parameters': details.get('parameters', []),
                    'requestBody': details.get('requestBody', {}),
                    'responses': details.get('responses', {}),
                    'tags': details.get('tags', [])
                }
    
    logger.info(f"Found {len(endpoints)} API endpoints")
    return endpoints


def parse_openapi_spec(query: Optional[str] = None) -> Dict[str, Any]:
    """Parse and query the OpenAPI specification, returning structured data.
    
    Args:
        query: Optional query to filter endpoints. If None, returns all endpoints.
               Examples: "cart", "checkout", "post", "customer"
        
    Returns:
        Dictionary with structured endpoint information:
        {
            "api_info": {
                "title": str,
                "version": str,
                "description": str,
                "base_url": str
            },
            "total_endpoints": int,
            "endpoints": [
                {
                    "path": str,
                    "method": str,
                    "operation_id": str,
                    "summary": str,
                    "description": str,
                    "tags": List[str],
                    "parameters": {
                        "path": [...],
                        "query": [...],
                        "header": [...]
                    },
                    "request_body": {
                        "content_type": str,
                        "schema": {...},
                        "example": {...},
                        "required": bool
                    },
                    "responses": {
                        "200": {"description": str, "schema": {...}},
                        ...
                    },
                    "security": [...]
                }
            ]
        }
    """
    global _SPEC_CACHE, _SPEC_CACHE_HASH
    
    if not OPENAPI_SPEC:
        return {
            "error": "OpenAPI spec not loaded",
            "message": "Please ensure checkout_api.yaml exists and is loaded"
        }
    
    if not isinstance(OPENAPI_SPEC, dict):
        return {
            "error": "Invalid spec type",
            "message": f"OpenAPI spec is {type(OPENAPI_SPEC)}, expected dict"
        }
    
    # Check if we have a cached parsed spec
    current_hash = hash(str(OPENAPI_SPEC))
    if _SPEC_CACHE is not None and _SPEC_CACHE_HASH == current_hash:
        logger.debug(f"Using cached spec data (query: {query})")
        # Filter cached data if query provided
        if query:
            query_lower = query.lower()
            filtered_endpoints = []
            for endpoint in _SPEC_CACHE['endpoints']:
                matches = (
                    query_lower in endpoint['path'].lower() or
                    query_lower in endpoint['operation_id'].lower() or
                    query_lower in endpoint['summary'].lower() or
                    query_lower in endpoint['method'].lower() or
                    any(query_lower in tag.lower() for tag in endpoint['tags'])
                )
                if matches:
                    filtered_endpoints.append(endpoint)
            
            return {
                'api_info': _SPEC_CACHE['api_info'],
                'total_endpoints': len(filtered_endpoints),
                'endpoints': filtered_endpoints
            }
        # Return full cached data if no query
        return _SPEC_CACHE.copy()
    
    logger.debug(f"Parsing OpenAPI spec with query: {query}")
    
    # Extract API info
    info = OPENAPI_SPEC.get('info', {})
    servers = OPENAPI_SPEC.get('servers', [])
    base_url = servers[0].get('url', '') if servers else ''
    
    api_info = {
        "title": info.get('title', 'Unknown API'),
        "version": info.get('version', 'Unknown'),
        "description": info.get('description', ''),
        "base_url": base_url
    }
    
    # Get all endpoints
    all_endpoints = get_api_endpoints()
    
    if isinstance(all_endpoints, dict) and 'error' in all_endpoints:
        return {
            "error": "Failed to parse endpoints",
            "message": all_endpoints['error'],
            "api_info": api_info
        }
    
    # Build structured endpoint list
    structured_endpoints = []
    
    for path, methods in all_endpoints.items():
        for method, details in methods.items():
            # Filter by query if provided
            if query:
                query_lower = query.lower()
                matches = (
                    query_lower in path.lower() or
                    query_lower in details['operationId'].lower() or
                    query_lower in details['summary'].lower() or
                    query_lower in method.lower() or
                    any(query_lower in tag.lower() for tag in details['tags'])
                )
                if not matches:
                    continue
            
            # Organize parameters by type
            parameters = details.get('parameters', [])
            organized_params = {
                'path': [p for p in parameters if p.get('in') == 'path'],
                'query': [p for p in parameters if p.get('in') == 'query'],
                'header': [p for p in parameters if p.get('in') == 'header']
            }
            
            # Extract request body info
            request_body_info = None
            request_body = details.get('requestBody', {})
            if request_body:
                content = request_body.get('content', {})
                json_content = content.get('application/json', {})
                schema = json_content.get('schema', {})
                
                request_body_info = {
                    'content_type': 'application/json',
                    'schema': schema,
                    'example': generate_example_from_schema(schema, OPENAPI_SPEC) if schema else None,
                    'required': request_body.get('required', False)
                }
            
            # Extract response info
            responses_info = {}
            for code, response_details in details.get('responses', {}).items():
                response_content = response_details.get('content', {})
                json_response = response_content.get('application/json', {})
                response_schema = json_response.get('schema', {})
                
                responses_info[code] = {
                    'description': response_details.get('description', ''),
                    'schema': response_schema,
                    'example': generate_example_from_schema(response_schema, OPENAPI_SPEC) if response_schema else None
                }
            
            # Extract security requirements
            security = details.get('security', OPENAPI_SPEC.get('security', []))
            
            endpoint_data = {
                'path': path,
                'method': method,
                'operation_id': details['operationId'],
                'summary': details['summary'],
                'description': details['description'],
                'tags': details['tags'],
                'parameters': organized_params,
                'request_body': request_body_info,
                'responses': responses_info,
                'security': security
            }
            
            structured_endpoints.append(endpoint_data)
    
    result = {
        'api_info': api_info,
        'total_endpoints': len(structured_endpoints),
        'endpoints': structured_endpoints
    }
    
    # Cache the full parsed spec (without query filtering)
    if query is None:
        _SPEC_CACHE = result.copy()
        _SPEC_CACHE_HASH = current_hash
        logger.debug("Cached parsed spec data")
    
    logger.info(f"Parsed {len(structured_endpoints)} endpoints" + (f" matching '{query}'" if query else ""))
    
    return result


def format_spec_analysis(spec_data: Dict[str, Any]) -> str:
    """Format structured spec analysis data for human-readable display.
    
    Args:
        spec_data: Dictionary returned from parse_openapi_spec()
        
    Returns:
        Formatted string representation of the API specification
    """
    if 'error' in spec_data:
        return f"❌ Error: {spec_data['message']}"
    
    api_info = spec_data.get('api_info', {})
    endpoints = spec_data.get('endpoints', [])
    total = spec_data.get('total_endpoints', 0)
    
    result = "=" * 80 + "\n"
    result += f"API: {api_info.get('title', 'Unknown')}\n"
    result += f"Version: {api_info.get('version', 'Unknown')}\n"
    result += f"Base URL: {api_info.get('base_url', 'N/A')}\n"
    result += f"Total Endpoints: {total}\n"
    result += "=" * 80 + "\n\n"
    
    # Group endpoints by tag
    by_tag = {}
    for endpoint in endpoints:
        tags = endpoint.get('tags', ['Untagged'])
        tag = tags[0] if tags else 'Untagged'
        if tag not in by_tag:
            by_tag[tag] = []
        by_tag[tag].append(endpoint)
    
    for tag, tag_endpoints in sorted(by_tag.items()):
        result += f"{'='*80}\n"
        result += f"📦 {tag.upper()}\n"
        result += f"{'='*80}\n\n"
        
        for endpoint in tag_endpoints:
            result += f"🔹 {endpoint['method']} {endpoint['path']}\n"
            result += f"   Summary: {endpoint['summary']}\n"
            result += f"   Operation ID: {endpoint['operation_id']}\n\n"
            
            # Path parameters
            path_params = endpoint['parameters'].get('path', [])
            if path_params:
                result += "   📋 Path Parameters:\n"
                for param in path_params:
                    required = "required" if param.get('required') else "optional"
                    result += f"      • {param['name']}: {param.get('description', 'N/A')} [{required}]\n"
                result += "\n"
            
            # Query parameters
            query_params = endpoint['parameters'].get('query', [])
            if query_params:
                result += "   📋 Query Parameters:\n"
                for param in query_params:
                    required = "required" if param.get('required') else "optional"
                    result += f"      • {param['name']}: {param.get('description', 'N/A')} [{required}]\n"
                result += "\n"
            
            # Request body
            if endpoint['request_body']:
                result += "   📄 Request Body:\n"
                result += f"      Required: {endpoint['request_body']['required']}\n"
                if endpoint['request_body'].get('example'):
                    result += f"      Example:\n"
                    example_json = json.dumps(endpoint['request_body']['example'], indent=2)
                    for line in example_json.split('\n'):
                        result += f"      {line}\n"
                result += "\n"
            
            # Responses
            responses = endpoint.get('responses', {})
            if responses:
                result += "   ✅ Response Codes:\n"
                for code, response_info in list(responses.items())[:3]:  # Show first 3
                    result += f"      • {code}: {response_info['description']}\n"
                result += "\n"
            
            result += "\n"
        
        result += "\n"
    
    return result
