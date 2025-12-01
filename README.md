# 🎯 API Vibe Agent Tester

### *Simple Instructions. Comprehensive API Tests.*

An intelligent AI agent that transforms natural language instructions into production-ready API tests. Just describe what you want to test - the agent analyzes specs, executes APIs, and generates Karate feature files.

## ✨ Features

- **🔍 OpenAPI Spec Analysis**: Dynamically parses and understands the Checkout API specification
- **🔗 Intelligent API Chaining**: Chains multiple API operations in logical sequences
- **✅ Response Validation**: Validates API responses against expected schemas
- **🎭 Test Scenario Generation**: Creates comprehensive test scenarios for different flows
- **📊 Detailed Reporting**: Provides actionable insights and test results
- **🔄 Retry Logic**: Built-in exponential backoff for resilient testing

## 📋 API Coverage

The agent understands and can test **35 API endpoints** across 4 categories:

- **Cart Operations** (15 endpoints): Add items, manage coupons, merge carts, etc.
- **Checkout Operations** (12 endpoints): Create sessions, set delivery, manage checkout
- **Customer Operations** (3 endpoints): Get, update, and refresh customer data
- **Order Operations** (4 endpoints): Create and manage order intents

## 🚀 Quick Start

### Run with ADK Web

```bash
# Start ADK web server (from project root)
adk web agents --port 8000 --host 0.0.0.0

# Access at http://localhost:8000
# Select "checkout_tester" agent
```

### Run Programmatically

```python
from google.adk.runners import InMemoryRunner
from agent_tester.agent import root_agent, runner

# Use the pre-configured runner
result = runner.run("Show me all cart endpoints")
print(result)
```

## 💡 Example Queries

### Explore API

```
"Show me all cart endpoints"
"What checkout operations are available?"
"List all customer management endpoints"
"Explain the order intent API"
```

### Generate Test Scenarios

```
"Generate a cart flow test scenario"
"Create an end-to-end checkout test"
"Show me a customer management test scenario"
```

### Execute Tests

```
"Test getting a cart"
"Execute a cart creation flow"
"Test the complete checkout process"
"Validate cart with items and coupons"
```

## 🏗️ Architecture

The agent uses a hierarchical architecture with specialized sub-agents:

```
┌─────────────────────────────────────┐
│  checkout_tester (Root Agent)       │
│  - Orchestrates testing workflows   │
└─────────────┬───────────────────────┘
              │
    ┌─────────┴─────────┐
    │                   │
    ▼                   ▼
┌────────────┐    ┌────────────────┐
│ Spec       │    │ Scenario       │
│ Analyzer   │    │ Generator      │
└────────────┘    └────────────────┘
                          │
                          ▼
                  ┌────────────────┐
                  │ Test           │
                  │ Executor       │
                  └────────────────┘
```

### Sub-Agents

1. **Spec Analyzer Agent** (`spec_analyzer_agent`)
   - Model: Gemini 2.5 Flash Lite
   - Purpose: Parses OpenAPI spec and explains endpoints
   - Tools: `parse_openapi_spec`, `get_api_endpoints`

2. **Scenario Generator Agent** (`scenario_generator_agent`)
   - Model: Gemini 2.5 Flash Lite
   - Purpose: Creates test scenarios and test plans
   - Tools: `generate_test_scenario`

3. **Test Executor Agent** (`test_executor_agent`)
   - Model: Gemini 2.5 Pro
   - Purpose: Executes API tests and validates responses
   - Tools: `make_api_request`, `validate_api_response`

## 🛠️ Available Tools

### 1. `parse_openapi_spec(query: str)`
Query the OpenAPI specification with natural language.

**Example:**
```python
parse_openapi_spec("show me cart endpoints")
```

### 2. `get_api_endpoints()`
Extract all API endpoints from the spec.

**Returns:** Dictionary of all endpoints with details

### 3. `generate_test_scenario(scenario_type: str)`
Generate comprehensive test scenarios.

**Scenario Types:**
- `cart_flow`: Cart operations testing
- `checkout_flow`: Checkout process testing
- `customer_flow`: Customer management testing
- `end_to_end`: Complete purchase flow

### 4. `make_api_request(...)`
Execute API requests to the Checkout API.

**Parameters:**
- `endpoint`: API endpoint path
- `method`: HTTP method (GET, POST, PUT, DELETE)
- `retail_id`: Retail ID (default: "se")
- `auth_token`: Bearer token for authentication
- `body`: Request body for POST/PUT
- `params`: Query parameters

### 5. `validate_api_response(response_json, expected_fields)`
Validate API responses against expected fields.

## 📊 Test Scenarios

### Cart Flow
1. List existing carts
2. Create/Get a cart
3. Add items to cart
4. Add coupons
5. Remove items
6. Clear cart

### Checkout Flow
1. Create cart with items
2. Create checkout session
3. Set customer info
4. Get delivery options
5. Select delivery option
6. Apply coupons
7. Get final session state

### End-to-End Flow
1. Customer management
2. Cart operations (items, services, coupons)
3. Checkout process (delivery, payment)
4. Order intent creation
5. Order verification

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_GENAI_USE_VERTEXAI=0
GOOGLE_API_KEY=your_api_key_here
CHECKOUT_AUTH_TOKEN=your_auth_token
```

### API Configuration

The agent is configured for the STAGE environment:
- **Base URL**: `https://stage.checkout.ingka.com`
- **Default Retail ID**: `se` (Sweden)
- **Timeout**: 30 seconds
- **Retry Attempts**: 5 with exponential backoff

## 📝 Logging

All operations are logged to `agent_tester.log` with DEBUG level.

```bash
# View logs
tail -f agent_tester.log

# Search logs
grep "API request" agent_tester.log
```

## 🎭 Example Test Session

```
User: "Show me the cart endpoints"

Agent: 🔍 Found 15 matching endpoints for 'cart':

📍 /api/{retail_id}/v1proto/cart/add_coupons
  • POST: Add coupons to a cart
    Operation ID: add-coupons-to-cart

📍 /api/{retail_id}/v1proto/cart/add_items
  • POST: Add items to a cart
    Operation ID: add-items-to-cart
...

User: "Generate a cart flow test and execute it"

Agent: I'll create and execute a comprehensive cart flow test:

🛒 Cart Flow Test Scenario
==========================
1. Listing existing carts...
   ✅ Status: 200
   ✓ Found 2 existing carts

2. Getting cart details...
   ✅ Status: 200
   ✓ Cart ID: abc-123
   ✓ Items: 3

3. Adding items to cart...
   ✅ Status: 200
   ✓ Added 2 items successfully
...
```

## 🚧 Limitations

- **Authentication Required**: Most endpoints require valid bearer tokens
- **Stage Environment**: Configured for STAGE, not production
- **Rate Limiting**: Subject to API rate limits
- **Schema Validation**: Basic validation; full schema compliance not guaranteed

## 🔮 Future Enhancements

- [ ] Mock data generation for all endpoints
- [ ] Performance benchmarking
- [ ] Load testing capabilities
- [ ] Response schema deep validation
- [ ] Test result persistence and reporting
- [ ] Integration with CI/CD pipelines
- [ ] Multi-environment support (STAGE/PROD)

## 📚 Resources

- [OpenAPI Spec](./checkout_api.yaml) - Full Checkout API specification
- [Checkout API Developer Guide](https://github.com/ingka-group-digital/caas/blob/master/code/services/checkout/docs/guide/checkout-api-developer-guide.md)
- [Google ADK Documentation](https://github.com/google/adk)

## 🤝 Contributing

This agent is designed to be extensible. To add new capabilities:

1. Add new tool functions in `agent.py`
2. Register tools with appropriate agents
3. Update test scenarios as needed
4. Test thoroughly before deployment

## 📄 License

INGKA GROUP INNER SOURCE LICENCE VERSION 1.0

---

**Built with ❤️ using Google ADK and Gemini AI**
