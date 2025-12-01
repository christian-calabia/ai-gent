# API Vibe Agent Tester

*Simple Instructions. Comprehensive API Tests.*

---

## 1. Problem Statement

**The Challenge:** Writing API tests is tedious and time-consuming.

Testing modern APIs—especially complex ones like e-commerce checkout systems—requires developers to:
- Understand OpenAPI specifications with dozens of endpoints
- Write repetitive test scenarios for each operation
- Handle authentication flows (OAuth, tokens)
- Maintain tests as APIs evolve

This manual process slows development cycles and introduces human error.

**The Solution:** What if you could describe tests in plain English and have an AI agent generate production-ready Karate feature files?

---

## 2. Why Agents?

Traditional automation scripts are rigid—they break when requirements change. Agents bring **intelligence and adaptability**.

### Agent Advantages

| Traditional Scripts | AI Agents |
|---------------------|-----------|
| Fixed logic paths | Dynamic reasoning |
| Manual maintenance | Self-adapting |
| One-size-fits-all | Context-aware responses |
| Breaks on edge cases | Handles ambiguity |

### Why Google ADK + Gemini?

- **Google ADK**: Production-ready agent orchestration with tool registration, conversation management, and multi-agent patterns out of the box
- **Gemini LLM**: Superior code generation with deep OpenAPI comprehension and structured output capabilities
- **Sequential Multi-Agent Pattern**: Specialized agents working in pipeline—each optimized for their specific task

---

## 3. What You Created

### The API Vibe Agent Tester

An intelligent testing agent that transforms natural language instructions into executable Karate test files.

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Root Agent (Orchestrator)                │
│                      gemini-2.5-pro                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    SequentialAgent Pipeline                  │
├─────────────────────────────────────────────────────────────┤
│  1. Spec Analyzer Agent    → Parses OpenAPI, maps endpoints │
│  2. Test Executor Agent    → Executes API tests, captures   │
│                               request/response data          │
│  3. Scenario Generator     → Creates Karate feature files   │
└─────────────────────────────────────────────────────────────┘
```

### Core Components

**Agents (3 specialized LLM agents):**
- `spec_analyzer_agent`: Understands OpenAPI specifications, drills into nested schemas
- `test_executor_agent`: Executes API tests, tracks state across calls, recovers from errors
- `scenario_generator_agent`: Generates executable Karate DSL code from test results

**Tools (13 Python functions):**
- `parse_openapi_spec()`: Query OpenAPI spec with natural language
- `get_api_endpoints()`: List all available API endpoints
- `get_http_examples()`: Access real HTTP request templates
- `make_api_request()`: Execute API calls with auto-OAuth
- `validate_api_response()`: Validate response fields
- `generate_test_scenario()`: Create scenarios from prompts
- `generate_karate_feature()`: Save Karate feature files
- `list_karate_features()`: List existing feature files
- `read_karate_feature()`: Read reference templates
- `update_karate_feature()`: Update existing feature files
- `save_test_result()`: Write test results to disk
- `get_test_suite_summary()`: Get summary of generated tests
- `get_oauth_token()`: OAuth 2.0 token management

**Configuration:**
- HOCON-based `agent_config.conf` for environment/model settings
- Markdown instruction files for agent prompts
- `.env` for secrets management

---

## 4. Demo

### Example Interaction

**User Input:**
> "Generate a test for adding items to cart and verifying the cart total"

**Agent Actions:**
1. Spec Analyzer identifies `/cart/add_items` and `/cart/get_cart` endpoints
2. Scenario Generator creates a multi-step test flow
3. Test Executor produces:

```gherkin
Feature: Cart Add and Verify Flow

  Background:
    * url baseUrl
    * def token = karate.call('oauth-token.feature').accessToken

  Scenario: Add items to cart and verify total
    Given path '/api/se/v1proto/cart/add_items'
    And header Authorization = 'Bearer ' + token
    And request { "items": [{ "item_no": "40340834", "quantity": 2 }] }
    When method POST
    Then status 200
    
    Given path '/api/se/v1proto/cart/get_cart'
    When method GET
    Then status 200
    And match response.items[0].quantity == 2
```

### Running the Agent

```bash
# Start the ADK web interface
./run_adk_web.sh

# Open browser at http://127.0.0.1:8000
# Interact via chat interface
```

---

## 5. The Build

### Tech Stack

| Component | Technology |
|-----------|------------|
| Agent Framework | Google ADK (Agent Development Kit) |
| LLM | Gemini 2.5 Pro / 3 Pro Preview |
| Language | Python 3.11+ |
| Configuration | HOCON |
| Test Output | Karate DSL (.feature files) |
| Auth | OAuth 2.0 Client Credentials |

### Project Structure

```
agent_tester/
├── agent.py              # Root agent definition
├── agent_config.conf     # HOCON configuration
├── core/                 # Framework components
│   ├── agent_factory.py  # Agent construction
│   ├── config_loader.py  # Configuration parsing
│   └── tool_loader.py    # Dynamic tool registration
├── tools/                # Python tool implementations
│   ├── api_tools.py      # HTTP request execution
│   ├── karate_tools.py   # Feature file management
│   ├── oauth_tools.py    # Token management
│   └── openapi_tools.py  # Spec parsing
├── instructions/         # Agent prompt templates
└── test_outputs/         # Generated feature files
```

### Key Design Decisions

1. **Sequential Agent Pattern**: Pipeline ensures each stage completes before the next, maintaining context fidelity

2. **External Instructions**: Agent prompts live in markdown files, not Python code—easy to iterate without redeployment

3. **Real HTTP Examples**: The `http/` directory contains 34 actual request templates the agent references for accurate payloads

4. **Environment-Based Secrets**: OAuth credentials and API keys in `.env`, sourced by shell scripts—no secrets in code

---

## 6. How to Reuse This Repository

This section guides you through adapting this agent to test **your own API**. Follow these steps to clone, customize, and run the agent for any OpenAPI-compliant service.

---

### Step 1: Clone the Repository

```bash
# Clone the repository
git clone <repository-url>
cd agent_tester

# Or if this is a subdirectory of a larger repo
git clone <parent-repo-url>
cd <parent-repo>/agent_tester
```

---

### Step 2: Modify Instruction Files

The agent behavior is controlled by markdown instruction files in the `instructions/` directory. Update these to match your API domain:

| File | Purpose | What to Modify |
|------|---------|----------------|
| `instructions/root_agent.md` | Main orchestrator prompt | Update API name, domain context, and high-level goals |
| `instructions/spec_analyzer.md` | OpenAPI parsing behavior | Adjust for your API's structure and naming conventions |
| `instructions/test_executor.md` | API execution logic | Update authentication patterns, base URLs, headers |
| `instructions/scenario_generator.md` | Karate test generation | Modify test patterns for your API's response structures |
| `instructions/test_scenarios.md` | Predefined test scenarios | Add scenarios specific to your API workflows |

**Example: Updating `root_agent.md`**

```markdown
# Your API Agent

You are an intelligent API testing agent for the **[Your API Name]** service.

## Domain Context
- This API handles [describe your API's purpose]
- Key operations include: [list main operations]
- Authentication: [OAuth 2.0 / API Key / Bearer Token / etc.]
```

---

### Step 3: Update Tools (If Needed)

The `tools/` directory contains Python functions the agent uses. Modify these based on your API's requirements:

| File | Purpose | When to Modify |
|------|---------|----------------|
| `tools/api_tools.py` | HTTP request execution | Custom headers, request transformations |
| `tools/oauth_tools.py` | Authentication | Different OAuth flows, API key auth |
| `tools/openapi_tools.py` | Spec parsing | Custom schema handling |
| `tools/karate_tools.py` | Test file generation | Different output formats |
| `tools/validation_tools.py` | Response validation | Custom validation rules |
| `tools/http_tools.py` | HTTP example loading | Different example formats |

**Common Modifications:**

```python
# tools/api_tools.py - Update base URL or headers
BASE_URL = "https://your-api.example.com/api/v1"

# tools/oauth_tools.py - Different auth mechanism
def get_auth_header():
    return {"X-API-Key": os.getenv("API_KEY")}
```

---

### Step 4: Update Configuration for Your API

#### 4.1 Replace the OpenAPI Specification

Replace `checkout_api.yaml` with your API's OpenAPI spec:

```bash
# Option A: Copy your spec file
cp /path/to/your/api-spec.yaml ./checkout_api.yaml

# Option B: Download from URL
curl -o checkout_api.yaml https://your-api.example.com/openapi.yaml
```

Or update the config to point to a different file. Edit `config.py`:

```python
# config.py - Update the spec path
API_SPEC_PATH = AGENT_DIR / "your_api.yaml"  # Change filename here
```

#### 4.2 Update `agent_config.conf`

Edit `agent_config.conf` to configure models, tools, and agent behavior:

```hocon
# agent_config.conf
model {
    name = "gemini-2.5-pro"  # Or your preferred model
}

# Update tool descriptions for your API
tools = [
    {
        function = "parse_openapi_spec"
        description = "Query the [Your API] OpenAPI specification"
    }
    # ... other tools
]
```

#### 4.3 Create Environment Variables

Create a `.env` file with your credentials:

```bash
# .env
GOOGLE_API_KEY=your-google-api-key

# OAuth credentials (if your API uses OAuth)
OAUTH_CLIENT_ID=your-client-id
OAUTH_CLIENT_SECRET=your-client-secret
OAUTH_TOKEN_URL=https://auth.your-api.com/oauth/token

# Or API Key auth
API_KEY=your-api-key

# API Base URL
API_BASE_URL=https://your-api.example.com/api/v1
```

#### 4.4 Add HTTP Examples (Optional)

Add example HTTP requests in the `http/` directory for better context:

```bash
# http/get-resource.http
GET https://your-api.example.com/api/v1/resources/123
Authorization: Bearer {{token}}
Content-Type: application/json
```

---

### Step 5: Create Python Virtual Environment

```bash
# Navigate to the project directory
cd agent_tester

# Create virtual environment (Python 3.11+ required)
python3 -m venv .venv

# Activate the virtual environment
# On macOS/Linux:
source .venv/bin/activate

# On Windows:
# .venv\Scripts\activate
```

---

### Step 6: Install Dependencies

Install all dependencies using `pyproject.toml`:

```bash
# Ensure you're in the virtual environment
source .venv/bin/activate

# Install the package and dependencies
pip install -e .

# Or install with dev dependencies
pip install -e ".[dev]"
```

**Verify installation:**

```bash
# Check that key packages are installed
pip list | grep -E "google-adk|httpx|pyyaml"
```

---

### Step 7: Run the Agent

#### Option A: Using the Shell Script

```bash
# Make the script executable (if needed)
chmod +x run_adk_web.sh

# Run the ADK web server
./run_adk_web.sh
```

#### Option B: Run Directly

```bash
# Activate virtual environment
source .venv/bin/activate

# Load environment variables
source .env

# Start ADK web server
adk web .
```

#### Access the Web Interface

Open your browser and navigate to:
```
http://127.0.0.1:8000
```

Select your agent from the dropdown and start testing!

---

### Quick Start Checklist

```
□ Clone repository
□ Modify instructions/root_agent.md with your API context
□ Update instructions/spec_analyzer.md for your API structure
□ Update instructions/test_executor.md for your auth pattern
□ Replace checkout_api.yaml with your OpenAPI spec
□ Create .env file with credentials
□ Create virtual environment: python3 -m venv .venv
□ Activate: source .venv/bin/activate
□ Install: pip install -e .
□ Run: ./run_adk_web.sh
□ Open: http://127.0.0.1:8000
```

---

### Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: google.adk` | Ensure venv is activated and run `pip install -e .` |
| OAuth token errors | Verify `.env` credentials and token URL |
| OpenAPI parsing fails | Validate your YAML spec with `openapi-spec-validator` |
| Port 8000 in use | Run `adk web . --port 8001` or kill existing process |
| Agent doesn't understand API | Update instruction files with more domain context |

---

## 7. If I Had More Time

### Immediate Improvements

- **Parallel Execution**: Run independent API calls concurrently
- **Test Assertions Library**: Pre-built validation patterns for common scenarios
- **Diff-Based Updates**: Intelligently merge changes into existing feature files

### Future Vision

- **Self-Healing Tests**: Agent detects test failures, analyzes API changes, and auto-fixes
- **Multi-API Support**: Extend beyond Checkout API to any OpenAPI spec
- **CI/CD Integration**: GitHub Action that generates tests on PR creation
- **Test Coverage Analysis**: Agent identifies untested endpoints and generates missing scenarios

### Dream Feature

**Conversational Test Debugging**: When a test fails, the agent explains *why* in plain English, suggests fixes, and can apply them automatically.