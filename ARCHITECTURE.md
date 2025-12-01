# API Vibe Agent Tester - Architecture

*Simple Instructions. Comprehensive API Tests.*

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              Client Interface                                    │
└─────────────────────────────────────────┬───────────────────────────────────────┘
                                          │
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                            AgentApplication                                      │
│                              (agent.py)                                          │
│  ┌─────────────────────────────────────────────────────────────────────────┐   │
│  │  • Entry point for ADK                                                    │   │
│  │  • Exposes root_agent for 'adk web' command                               │   │
│  │  • Manages application lifecycle                                          │   │
│  └─────────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────┬───────────────────────────────────────┘
                                          │
                    ┌─────────────────────┴─────────────────────┐
                    │                                           │
                    ▼                                           ▼
┌─────────────────────────────────────┐     ┌─────────────────────────────────────┐
│        ResourceManager              │     │          AgentFactory               │
│     (core/resource_manager.py)      │     │     (core/agent_factory.py)         │
│  ──────────────────────────────     │     │  ──────────────────────────────     │
│  Facade for:                        │     │  Factory/Builder patterns:          │
│  • ConfigLoader (HOCON parsing)     │     │  • Creates LlmAgent instances       │
│  • Directory initialization         │     │  • Creates SequentialAgent          │
│  • OpenAPI spec loading             │     │  • Wires sub-agent relationships    │
│  • HTTP examples discovery          │     │  • Injects tools via ToolLoader     │
│  • Reference template loading       │     │  • Configures retry options         │
└─────────────────────────────────────┘     └─────────────────────────────────────┘
                    │                                           │
                    │                                           │
                    ▼                                           ▼
┌─────────────────────────────────────┐     ┌─────────────────────────────────────┐
│         ConfigLoader                │     │          ToolLoader                 │
│     (core/config_loader.py)         │     │     (core/tool_loader.py)           │
│  ──────────────────────────────     │     │  ──────────────────────────────     │
│  HOCON configuration parsing:       │     │  Dynamic tool loading:              │
│  • AgentConfig (model, retry)       │     │  • Reflection-based import          │
│  • ToolDefinition                   │     │  • Tool caching                     │
│  • AgentToolSet                     │     │  • Agent-specific tool sets         │
│  • AgentDefinition                  │     │  • Function validation              │
└─────────────────────────────────────┘     └─────────────────────────────────────┘
```

---

## Agent Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           checkout_tester                                        │
│                        (SequentialAgent - Root)                                  │
│                                                                                  │
│  Description: Sequential orchestrator that runs spec analysis, test execution,  │
│               and scenario generation in order                                   │
└─────────────────────────────────────────────────────────────────────────────────┘
                                          │
                                          │ Sequential Pipeline
                    ┌─────────────────────┼─────────────────────┐
                    │                     │                     │
                    ▼                     ▼                     ▼
         ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
         │  Step 1          │  │  Step 2          │  │  Step 3          │
         │                  │  │                  │  │                  │
         │ spec_analyzer    │─▶│ test_executor    │─▶│ scenario_        │
         │ _agent           │  │ _agent           │  │ generator_agent  │
         │                  │  │                  │  │                  │
         │ (LlmAgent)       │  │ (LlmAgent)       │  │ (LlmAgent)       │
         └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘
                  │                     │                     │
         ┌────────┴────────┐   ┌────────┴────────┐   ┌────────┴────────┐
         │ Tools:          │   │ Tools:          │   │ Tools:          │
         │ • parse_openapi │   │ • parse_openapi │   │ • read_karate   │
         │ • get_endpoints │   │ • make_api_req  │   │ • gen_scenario  │
         │ • get_http_ex   │   │ • validate_resp │   │ • gen_karate    │
         └─────────────────┘   │ • save_result   │   │ • save_result   │
                               │ • get_http_ex   │   │ • get_summary   │
                               └─────────────────┘   └─────────────────┘
```

---

## Core Module Architecture

```
core/
├── __init__.py              # Package exports
├── agent_factory.py         # Agent creation (Factory + Builder patterns)
├── config_loader.py         # HOCON configuration parsing
├── logging_config.py        # Logging setup
├── model_factory.py         # Gemini model creation with retry
├── resource_manager.py      # Resource facade (Dependency Injection)
├── startup_display.py       # Console startup banner
└── tool_loader.py           # Dynamic tool loading (Strategy pattern)
```

### Design Patterns Used

| Pattern | Implementation | Purpose |
|---------|----------------|---------|
| **Facade** | `ResourceManager` | Simplifies resource access |
| **Factory** | `AgentFactory`, `ModelFactory` | Creates agents and models |
| **Strategy** | `ToolLoader` | Swappable tool loading strategies |
| **Dependency Injection** | `ResourceManager` → `ConfigLoader` | Testable, decoupled components |
| **Application** | `AgentApplication` | Manages lifecycle |

---

## Tools Architecture

```
tools/
├── __init__.py              # Central exports (13 functions)
├── oauth_tools.py           # OAuth 2.0 client credentials flow
├── openapi_tools.py         # OpenAPI spec parsing & endpoint discovery
├── http_tools.py            # HTTP example file reading
├── api_tools.py             # HTTP/2 request execution with auto-OAuth
├── validation_tools.py      # Response field validation
├── scenario_tools.py        # Test scenario generation from prompts
├── karate_tools.py          # Karate feature file CRUD operations
└── test_suite_generator.py  # Test suite summary utilities
```

### Tool Dependencies

```
┌────────────────────────────────────────────────────────────────────────┐
│                          External APIs                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────┐ │
│  │ Microsoft Azure  │  │ Checkout API     │  │ Gemini LLM           │ │
│  │ AD (OAuth)       │  │ (stage.checkout) │  │ (gemini-2.5-pro)     │ │
│  └────────┬─────────┘  └────────┬─────────┘  └──────────────────────┘ │
└───────────┼─────────────────────┼────────────────────────────────────-─┘
            │                     │
            ▼                     ▼
┌───────────────────┐   ┌───────────────────┐
│   oauth_tools     │──▶│    api_tools      │
│   ─────────────   │   │    ──────────     │
│   • get_oauth_    │   │   • make_api_     │
│     token()       │   │     request()     │
│   • Token cache   │   │   • Auto-inject   │
│   • 59min expiry  │   │     OAuth token   │
└───────────────────┘   └─────────┬─────────┘
                                  │
                                  ▼
                        ┌───────────────────┐
                        │ validation_tools  │
                        │ ─────────────     │
                        │ • validate_api_   │
                        │   response()      │
                        │ • Field checking  │
                        └───────────────────┘

┌───────────────────┐   ┌───────────────────┐   ┌───────────────────┐
│  openapi_tools    │   │   http_tools      │   │  scenario_tools   │
│  ─────────────    │   │   ──────────      │   │  ─────────────    │
│  • parse_openapi_ │   │  • get_http_      │   │  • generate_test_ │
│    spec()         │   │    examples()     │   │    scenario()     │
│  • get_api_       │   │  • Read .http     │   │  • From markdown  │
│    endpoints()    │   │    files          │   │    instructions   │
└───────────────────┘   └───────────────────┘   └─────────┬─────────┘
                                                          │
                                                          ▼
                                                ┌───────────────────┐
                                                │   karate_tools    │
                                                │   ────────────    │
                                                │  • generate_      │
                                                │    karate_feature │
                                                │  • list_karate_   │
                                                │    features       │
                                                │  • read_karate_   │
                                                │    feature        │
                                                │  • update_karate_ │
                                                │    feature        │
                                                │  • save_test_     │
                                                │    result         │
                                                └───────────────────┘
```

---

## Configuration Architecture

```
agent_config.conf (HOCON)
│
├── model
│   ├── name: "gemini-2.5-pro"
│   └── retry
│       ├── attempts: 5
│       ├── exp_base: 7
│       ├── initial_delay: 1
│       └── http_status_codes: [429, 500, 503, 504]
│
├── tools[] (13 tool definitions)
│   └── { function, description }
│
├── agent_tool_sets[] (4 sets)
│   ├── spec_analyzer: [3 tools]
│   ├── test_executor: [5 tools] - includes parse_openapi_spec for error recovery
│   ├── scenario_generator: [5 tools]
│   └── root: []
│
├── agents[] (4 agents)
│   ├── spec_analyzer_agent (LlmAgent)
│   ├── test_executor_agent (LlmAgent)
│   ├── scenario_generator_agent (LlmAgent)
│   └── checkout_tester (SequentialAgent, is_root=true)
│
├── logging
│   ├── filename: "agent_tester.log"
│   ├── level: "DEBUG"
│   └── format: "%(filename)s:%(lineno)s..."
│
└── directories
    ├── test_outputs: "test_outputs"
    └── test_template: "test_template"
```

---

## Data Flow

### Request Flow: "Generate cart tests"

```
1. User Input
   │
   ▼
2. ADK Web Interface (http://127.0.0.1:8000)
   │
   ▼
3. InMemoryRunner
   │
   ▼
4. checkout_tester (SequentialAgent)
   │
   ├──▶ Step 1: spec_analyzer_agent
   │    │
   │    ├── parse_openapi_spec("cart")
   │    │   └── Returns: endpoint schemas, methods
   │    │
   │    ├── get_api_endpoints("cart")
   │    │   └── Returns: 15 cart endpoints
   │    │
   │    └── get_http_examples("add-items")
   │        └── Returns: .http file content
   │
   ├──▶ Step 2: test_executor_agent
   │    │
   │    ├── get_oauth_token()
   │    │   └── Returns: Bearer token (cached)
   │    │
   │    ├── make_api_request(POST, /cart/add_items, {...})
   │    │   └── Returns: {status: 200, body: {...}}
   │    │
   │    ├── validate_api_response(response, ["cart_id", "items"])
   │    │   └── Returns: validation result
   │    │
   │    └── save_test_result("cart_test", {...})
   │        └── Writes: test_outputs/json/cart_test.json
   │
   └──▶ Step 3: scenario_generator_agent
        │
        ├── read_karate_feature("checkout_complete_reference.feature")
        │   └── Returns: reference template
        │
        ├── generate_test_scenario("cart flow")
        │   └── Returns: structured scenario
        │
        └── generate_karate_feature("cart_flow", content)
            └── Writes: test_outputs/cart_flow.feature

5. Response returned to user with generated .feature file location
```

---

## File Structure

```
agent_tester/
│
├── agent.py                      # Entry point, exposes root_agent
├── agent_config.conf             # HOCON configuration
├── config.py                     # Legacy config (deprecated)
├── tools_config.py               # Tool module configuration
│
├── core/                         # Framework components
│   ├── __init__.py
│   ├── agent_factory.py          # Agent creation
│   ├── config_loader.py          # HOCON parsing (414 lines)
│   ├── logging_config.py         # Log setup
│   ├── model_factory.py          # Gemini model factory
│   ├── resource_manager.py       # Resource facade (268 lines)
│   ├── startup_display.py        # Console banner
│   └── tool_loader.py            # Dynamic tool loading (192 lines)
│
├── tools/                        # Tool implementations
│   ├── __init__.py               # Exports 13 functions
│   ├── api_tools.py              # HTTP requests
│   ├── http_tools.py             # .http file reading
│   ├── karate_tools.py           # Karate CRUD
│   ├── oauth_tools.py            # OAuth 2.0
│   ├── openapi_tools.py          # OpenAPI parsing
│   ├── scenario_tools.py         # Scenario generation
│   ├── test_suite_generator.py   # Suite summary
│   └── validation_tools.py       # Response validation
│
├── instructions/                 # Agent prompts (Markdown)
│   ├── root_agent.md
│   ├── spec_analyzer.md
│   ├── scenario_generator.md
│   ├── test_executor.md
│   └── test_scenarios.md
│
├── http/                         # Real HTTP examples (34 files)
│   ├── add-items.http
│   ├── get-cart.http
│   ├── create-session.http
│   └── ...
│
├── test_template/                # Reference templates
│   ├── checkout_complete_reference.feature
│   └── oauth-token.feature
│
├── test_outputs/                 # Generated files
│   ├── *.feature                 # Karate tests
│   ├── json/                     # JSON results
│   └── http/                     # HTTP captures
│
├── .env                          # Secrets (GOOGLE_API_KEY, OAUTH_*)
├── run_adk_web.sh                # Start ADK web interface
└── run_karate_tests.sh           # Execute Karate tests
```

---

## Technology Stack

| Layer | Technology |
|-------|------------|
| Agent Framework | Google ADK (Agent Development Kit) |
| LLM | Gemini 2.5 Pro / 3 Pro Preview |
| Language | Python 3.11+ |
| Configuration | HOCON (pyhocon) |
| API Spec | OpenAPI 3.0 (YAML) |
| HTTP Client | httpx (HTTP/2) |
| Auth | OAuth 2.0 Client Credentials (Azure AD) |
| Test Output | Karate DSL (.feature files) |
| Test Runner | Karate (Java) |

---

## Deployment

```bash
# 1. Set up environment
source .venv/bin/activate

# 2. Configure secrets
cp .env.example .env
# Edit .env with GOOGLE_API_KEY, OAUTH_* credentials

# 3. Start ADK web interface
./run_adk_web.sh

# 4. Access at http://127.0.0.1:8000

# 5. Run generated Karate tests
./run_karate_tests.sh
```

---

*Built for IKEA AI Hackathon 2025*
