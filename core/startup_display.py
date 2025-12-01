"""Startup display module.

Handles printing of startup information and available features.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional


class StartupDisplay:
    """Displays startup information for the agent.
    
    This class handles all console output during agent initialization,
    including feature lists, endpoint counts, and example queries.
    """
    
    SEPARATOR = "=" * 80
    
    def __init__(
        self,
        agent_name: str = "checkout_tester",
        log_file: str = "agent_tester.log",
    ):
        """Initialize the startup display.
        
        Args:
            agent_name: Name of the agent.
            log_file: Name of the log file.
        """
        self._agent_name = agent_name
        self._log_file = log_file
    
    def print_startup_info(
        self,
        openapi_spec: Optional[Dict[str, Any]],
        get_endpoints_func: Optional[Callable[[], List[str]]] = None,
    ) -> None:
        """Print complete startup information.
        
        Args:
            openapi_spec: Loaded OpenAPI specification.
            get_endpoints_func: Function to get API endpoints.
        """
        self._print_header()
        self._print_available_operations()
        self._print_authentication_info()
        self._print_test_scenarios()
        self._print_endpoints_info(openapi_spec, get_endpoints_func)
        self._print_example_queries()
        self._print_ready_message()
    
    def _print_header(self) -> None:
        """Print the header section."""
        print(f"\n{self.SEPARATOR}")
        print("🧪 Checkout API Testing Agent")
        print(self.SEPARATOR)
        print(f"Agent Name: {self._agent_name}")
        print(f"Log File: {self._log_file}")
        print(self.SEPARATOR)
    
    def _print_available_operations(self) -> None:
        """Print available operations section."""
        print("\n📋 Available Operations:")
        operations = [
            "OpenAPI Spec Analysis",
            "API Endpoint Discovery",
            "HTTP Request Examples (Real .http files)",
            "Test Scenario Generation",
            "Karate Feature File Generation",
            "Karate Feature File Management (List/Read/Update)",
            "API Request Execution",
            "Response Validation",
            "Test Result Saving",
            "Multi-step Test Chaining",
        ]
        for op in operations:
            print(f"  ✓ {op}")
        print(self.SEPARATOR)
    
    def _print_authentication_info(self) -> None:
        """Print authentication information section."""
        print("\n🔐 Authentication:")
        print("  • OAuth 2.0 Client Credentials Flow")
        print("  • Tenant: Microsoft Azure AD")
        print("  • Automatic token refresh")
        print("  • Token caching enabled")
        print(self.SEPARATOR)
    
    def _print_test_scenarios(self) -> None:
        """Print test scenario types section."""
        print("\n🎯 Test Scenario Types:")
        scenarios = [
            ("cart_flow", "Cart operations testing"),
            ("checkout_flow", "Checkout process testing"),
            ("customer_flow", "Customer management testing"),
            ("end_to_end", "Complete purchase flow"),
        ]
        for name, description in scenarios:
            print(f"  - {name}: {description}")
        print(self.SEPARATOR)
    
    def _print_endpoints_info(
        self,
        openapi_spec: Optional[Dict[str, Any]],
        get_endpoints_func: Optional[Callable[[], List[str]]],
    ) -> None:
        """Print API endpoints information section.
        
        Args:
            openapi_spec: Loaded OpenAPI specification.
            get_endpoints_func: Function to get API endpoints.
        """
        print("\n🔗 API Endpoints Loaded:")
        
        if not openapi_spec:
            print("  ⚠️ OpenAPI spec not loaded")
            print(self.SEPARATOR)
            return
        
        if get_endpoints_func is None:
            print("  ⚠️ Endpoint function not available")
            print(self.SEPARATOR)
            return
        
        try:
            endpoints = get_endpoints_func()
            print(f"  Total Endpoints: {len(endpoints)}")
            
            # Count by category
            categories = {
                "Cart Operations": "/cart/",
                "Checkout Operations": "/checkout_session/",
                "Customer Operations": "/customer/",
                "Order Operations": "/order_intent/",
            }
            
            for category_name, path_pattern in categories.items():
                count = sum(1 for p in endpoints if path_pattern in p)
                print(f"  - {category_name}: {count}")
                
        except Exception as e:
            print(f"  ⚠️ Error loading endpoints: {e}")
        
        print(self.SEPARATOR)
    
    def _print_example_queries(self) -> None:
        """Print example queries section."""
        print("\n💡 Example Queries:")
        examples = [
            '"Show me all cart endpoints"',
            '"Generate a Karate feature file for cart operations"',
            '"List all existing Karate feature files"',
            '"Update the cart operations feature file"',
            '"Generate an end-to-end test scenario"',
            '"Test the cart creation flow with real API calls"',
            '"What checkout operations are available?"',
            '"Execute a full cart-to-checkout test"',
        ]
        for example in examples:
            print(f"  • {example}")
        print(self.SEPARATOR + "\n")
    
    def _print_ready_message(self) -> None:
        """Print the ready message."""
        print("🚀 Ready to test Checkout API with automatic OAuth authentication!")
        print(self.SEPARATOR + "\n")
