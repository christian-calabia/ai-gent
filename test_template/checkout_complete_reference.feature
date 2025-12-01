Feature: IKEA Checkout API - Complete Reference Guide
  Master reference containing all working API patterns for IKEA Checkout API.
  Use as source of truth when generating new Karate tests.
  
  ⚠️ CRITICAL RULES - DO NOT DEVIATE:
  1. Customer ID: '' + java.util.UUID.randomUUID() (NO PREFIX!)
  2. Response: checkout_session_id (NOT session_id)
  3. Request: item_number (NOT article_no, item_no, articleNo)
  4. add_items: Only assert status 200 (DO NOT assert response.items - varies)
  5. Valid items: 50097995, 70351725, 90558353
  6. remove_items: Use item_numbers array of strings (NOT items objects)
  7. Session request: Nested {"checkout_session": {"checkout_session_id": "..."}}
  8. create_session: MUST have purchase_type, supported_delivery_types, supported_payment_types
  9. URL: Always full url, then separate path statement
  10. OAuth: authResult = call read('oauth-token.feature'), access authResult.access_token
  
  ⚠️ API CHAINING RULES - CRITICAL FOR DEPENDENT REQUESTS:
  11. Chain dependent API calls in ONE Scenario (variables NOT shared between Scenarios)
  12. Extract IDs after requests: * def cartId = response.cart_id
  13. Reuse extracted IDs: "cart_id": "#(cartId)"
  14. WRONG: Separate Scenarios for create cart → add items → verify (cartId gets lost!)
  15. CORRECT: Single Scenario with multiple Given/When/Then blocks sharing variables

  Background: Setup authentication and base configuration
    * url 'https://stage.checkout.ingka.com'
    * def retailId = 'se'
    * def apiVersion = 'v1proto'
    # IMPORTANT: Generate customer ID using this EXACT pattern - do NOT use 'test-customer-' prefix
    * def customerId = '' + java.util.UUID.randomUUID()
    * def customerSource = 'OTHER'
    * def channel = 'ONLINE'
    * def languageCode = 'EN'
    # Valid test items - use these item numbers
    * def itemNumber1 = '50097995'
    * def itemNumber2 = '70351725'
    * def itemNumber3 = '90558353'
    
    # OAuth 2.0 Authentication - call external oauth feature
    * def authResult = call read('oauth-token.feature')
    * def accessToken = authResult.access_token
    * def authHeader = 'Bearer ' + accessToken

  # ============================================================================
  # CART OPERATIONS
  # ============================================================================

  Scenario: Cart - Get or Create Cart
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/get_cart'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "language_code": "#(languageCode)",
        "shipping_address": {
          "country": "SE",
          "postal_code": "12345"
        }
      }
      """
    When method POST
    Then status 200
    And match response.cart_id == '#string'
    * def cartId = response.cart_id
    * print 'Cart ID:', cartId

  Scenario: Cart - Add Items
    # Prerequisites: Must have cart_id from get_cart
    * def cartId = 'existing-cart-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/add_items'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "items": [
          {
            "item_number": "#(itemNumber1)",
            "quantity": 2
          }
        ]
      }
      """
    When method POST
    Then status 200
    # IMPORTANT: add_items returns a full cart object, NOT just items
    # Do NOT assert on response.items - the response structure varies
    # Just verify status 200 is sufficient
    # Note: Use item_number field, NOT article_no or item_no
    # Note: Do NOT include item_type field

  Scenario: Cart - Remove Items
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/remove_items'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "item_numbers": [
          "#(itemNumber1)",
          "#(itemNumber2)"
        ]
      }
      """
    When method POST
    Then status 200
    # Note: Use item_numbers array (strings only), NOT items array with objects

  Scenario: Cart - Get Cart with Services
    * def cartId = 'existing-cart-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/get_cart'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "channel": "ONLINE",
        "cart_id": "#(cartId)",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "language_code": "#(languageCode)",
        "shipping_address": {
          "country": "SE",
          "postal_code": "21647"
        },
        "supported_services": {
          "types": [
            "ASSEMBLY",
            "INSTALLATION",
            "FURNITURE_REMOVAL",
            "MATTRESS_REMOVAL",
            "SOFA_REMOVAL",
            "WHITE_GOODS_REMOVAL"
          ]
        }
      }
      """
    When method POST
    Then status 200
    And match response.eligible_services == '#present'

  Scenario: Cart - Add Service (Item-specific)
    * def cartId = 'existing-cart-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/add_service'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "items": [
          {
            "item_number": "#(itemNumber2)",
            "service_quantity": 1
          }
        ],
        "service_type": "ASSEMBLY",
        "shipping_address": {
          "country": "SE",
          "postal_code": "21647"
        }
      }
      """
    When method POST
    Then status 200

  Scenario: Cart - Add Service (General, not item-specific)
    * def cartId = 'existing-cart-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/add_service'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "service_quantity": 1,
        "service_type": "SOFA_REMOVAL",
        "shipping_address": {
          "country": "SE",
          "postal_code": "21647"
        }
      }
      """
    When method POST
    Then status 200
    # Note: For general services, omit items array

  Scenario: Cart - Remove Service (Item-specific)
    * def cartId = 'existing-cart-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/remove_service'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "items": [
          {
            "item_number": "#(itemNumber2)"
          }
        ],
        "service_type": "ASSEMBLY",
        "shipping_address": {
          "country": "SE",
          "postal_code": "21647"
        }
      }
      """
    When method POST
    Then match [200, 400] contains responseStatus

  Scenario: Cart - Remove Service (Alternative with item_numbers)
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/remove_service'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "item_numbers": ["#(itemNumber1)"],
        "service_type": "ASSEMBLY"
      }
      """
    When method POST
    Then match [200, 400] contains responseStatus

  Scenario: Cart - Clear Cart
    * def cartId = 'existing-cart-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/clear_cart'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        }
      }
      """
    When method POST
    Then status 200

  # ============================================================================
  # CHECKOUT SESSION OPERATIONS
  # ============================================================================

  Scenario: Checkout Session - Create from Cart
    * def cartId = 'existing-cart-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/checkout_session/create_session'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "purchase_type": "PRIVATE",
        "supported_delivery_types": {
          "delivery_time_window_search_range_in_days": 7,
          "home_delivery": [{"type": "HOME_DELIVERY_STANDARD"}],
          "store_pickup": [{"type": "CLICK_COLLECT", "max_pickup_locations": 50}]
        },
        "supported_payment_types": ["REGULAR"]
      }
      """
    When method POST
    Then status 200
    And match response.checkout_session_id == '#string'
    * def sessionId = response.checkout_session_id
    # Note: Response field is checkout_session_id, NOT session_id
    # Note: purchase_type, supported_delivery_types, and supported_payment_types are REQUIRED

  Scenario: Checkout Session - Get Session
    * def sessionId = 'existing-session-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/checkout_session/get_session'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "checkout_session": {
          "checkout_session_id": "#(sessionId)"
        },
        "language_code": "#(languageCode)"
      }
      """
    When method POST
    Then status 200
    # Note: Request must use nested structure: {"checkout_session": {"checkout_session_id": "..."}}

  Scenario: Checkout Session - Set Customer
    * def sessionId = 'existing-session-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/checkout_session/set_customer'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "checkout_session": {
          "checkout_session_id": "#(sessionId)"
        },
        "customer": {
          "first_name": "John",
          "last_name": "Doe",
          "email": "john.doe@example.com",
          "phone": {
            "country_code": "46",
            "number": "701234567"
          }
        }
      }
      """
    When method POST
    Then status 200

  Scenario: Checkout Session - List Sessions
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/checkout_session/list_sessions'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "channel": "#(channel)",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        }
      }
      """
    When method POST
    Then status 200
    And match response.checkout_sessions == '#present'

  Scenario: Checkout Session - Refresh Session
    * def sessionId = 'existing-session-id-here'
    
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/checkout_session/refresh_session'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "checkout_session": {
          "checkout_session_id": "#(sessionId)"
        }
      }
      """
    When method POST
    Then status 200
    # Note: Use this after cart modifications to update the session

  # ============================================================================
  # API CHAINING EXAMPLES - USE THIS PATTERN FOR DEPENDENT REQUESTS
  # ============================================================================
  # 
  # ⚠️ CRITICAL: In Karate, each Scenario runs independently!
  # Variables defined in one Scenario are NOT available in other Scenarios.
  # 
  # ❌ WRONG - This will FAIL because cartId is lost between scenarios:
  #   Scenario: Create Cart
  #     * def cartId = response.cart_id
  #   Scenario: Add Items
  #     And request { "cart_id": "#(cartId)" }  <-- cartId is UNDEFINED!
  #
  # ✅ CORRECT - Chain requests in ONE Scenario:
  #   Scenario: Cart Flow - Create and Add Items
  #     # Step 1: Create cart
  #     ...
  #     * def cartId = response.cart_id
  #     # Step 2: Add items (uses cartId from Step 1)
  #     And request { "cart_id": "#(cartId)" }  <-- cartId is available!
  #
  # ============================================================================

  Scenario: API Chaining Example - Simple Cart Flow
    # This demonstrates proper API chaining - all steps in ONE Scenario
    # Variables like cartId persist throughout the entire Scenario
    
    # Step 1: Get or Create Cart
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/get_cart'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "channel": "#(channel)",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "language_code": "#(languageCode)"
      }
      """
    When method POST
    Then status 200
    And match response.cart_id == '#string'
    # IMPORTANT: Extract cartId for use in subsequent requests
    * def cartId = response.cart_id
    * print 'Created cart with ID:', cartId
    
    # Step 2: Add Items to Cart (uses cartId from Step 1)
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/add_items'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "#(channel)",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "items": [
          {
            "item_number": "#(itemNumber1)",
            "quantity": 2
          }
        ]
      }
      """
    When method POST
    Then status 200
    
    # Step 3: Verify Cart Contents (uses same cartId)
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/get_cart'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "channel": "#(channel)",
        "cart_id": "#(cartId)",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "language_code": "#(languageCode)"
      }
      """
    When method POST
    Then status 200
    And match response.cart_id == cartId
    # Verify item was added
    And match response.items[*].item_number contains itemNumber1

  Scenario: Complete Workflow - Cart to Checkout
    # Step 1: Create cart
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/get_cart'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "language_code": "#(languageCode)"
      }
      """
    When method POST
    Then status 200
    * def cartId = response.cart_id

    # Step 2: Add items
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/add_items'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "items": [
          {
            "item_number": "#(itemNumber2)",
            "quantity": 1
          }
        ]
      }
      """
    When method POST
    Then status 200

    # Step 3: Add service
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/add_service'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "items": [
          {
            "item_number": "#(itemNumber2)",
            "service_quantity": 1
          }
        ],
        "service_type": "ASSEMBLY",
        "shipping_address": {
          "country": "SE",
          "postal_code": "21647"
        }
      }
      """
    When method POST
    Then status 200

    # Step 4: Create checkout session
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/checkout_session/create_session'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "purchase_type": "PRIVATE",
        "supported_delivery_types": {
          "delivery_time_window_search_range_in_days": 7,
          "home_delivery": [{"type": "HOME_DELIVERY_STANDARD"}]
        },
        "supported_payment_types": ["REGULAR"]
      }
      """
    When method POST
    Then status 200
    * def sessionId = response.checkout_session_id

    # Step 5: Update cart (add more items)
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/cart/add_items'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "cart_id": "#(cartId)",
        "channel": "ONLINE",
        "customer": {
          "customer_id": "#(customerId)",
          "customer_source": "#(customerSource)"
        },
        "items": [
          {
            "item_number": "#(itemNumber1)",
            "quantity": 2
          }
        ]
      }
      """
    When method POST
    Then status 200

    # Step 6: Refresh session to sync changes
    Given url 'https://stage.checkout.ingka.com'
    And path '/api', retailId, apiVersion, '/checkout_session/refresh_session'
    And header Authorization = authHeader
    And header Content-Type = 'application/json'
    And request
      """
      {
        "checkout_session": {
          "checkout_session_id": "#(sessionId)"
        }
      }
      """
    When method POST
    Then status 200

  # ============================================================================
  # KEY PATTERNS AND RULES
  # ============================================================================
  #
  # ⚠️ API CHAINING (CRITICAL):
  # - Chain dependent requests in ONE Scenario
  # - Variables like cartId, sessionId are NOT shared between Scenarios
  # - Extract IDs: * def cartId = response.cart_id
  # - Reuse IDs: "cart_id": "#(cartId)"
  # - WRONG: Separate Scenario for each API call
  # - CORRECT: Single Scenario with multiple Given/When/Then blocks
  #
  # FIELD NAMING:
  # - Use "item_number" (NOT "article_no", "item_no", or "articleNo")
  # - Use "checkout_session_id" in responses (NOT "session_id")
  # - Do NOT include "item_type" field in requests
  #
  # VALID ITEM NUMBERS:
  # - 50097995 (itemNumber1) - Standard test item
  # - 70351725 (itemNumber2) - Standard test item
  # - 90558353 (itemNumber3) - Alternative test item
  #
  # CART OPERATIONS:
  # - Always get/create cart first (get_cart) to obtain cart_id
  # - cart_id is required for: add_items, add_service, remove_service, clear_cart
  # - cart_id is optional for: remove_items (uses customer identification)
  #
  # REMOVE ITEMS STRUCTURE:
  # - Use "item_numbers" array containing strings
  # - Example: {"item_numbers": ["50097995", "70351725"]}
  # - Do NOT use items array with objects
  #
  # ADD ITEMS RESPONSE:
  # - add_items returns a full cart object (varies by implementation)
  # - Do NOT assert specific response fields like response.items
  # - Only assert status 200 is sufficient
  # - If you need to verify items, use get_cart after add_items
  #
  # CHECKOUT SESSION:
  # - create_session requires: purchase_type, supported_delivery_types, supported_payment_types
  # - Response field is "checkout_session_id" NOT "session_id"
  # - WRONG: response.session_id
  # - CORRECT: response.checkout_session_id
  # - For get_session/refresh_session: Request uses nested object {"checkout_session": {"checkout_session_id": "..."}}
  # - Response contains: checkout_session_id (at root level)
  #
  # SERVICES:
  # - Item-specific services: Include items array with item_number and service_quantity
  # - General services: Omit items array, only service_quantity at root level
  # - Available service types: ASSEMBLY, INSTALLATION, SOFA_REMOVAL, FURNITURE_REMOVAL, etc.
  #
  # KARATE SCENARIO RULES (API CHAINING):
  # - Each Scenario is independent - variables DON'T carry over between scenarios
  # - For dependent requests (cart → add items → checkout): use ONE Scenario
  # - Extract IDs after each request: * def cartId = response.cart_id
  # - Reuse extracted IDs: "cart_id": "#(cartId)"
  # - Use Background section for shared setup (auth, base URLs, common variables)
  # - Only use separate Scenarios for truly independent test cases
  #
  # AUTHENTICATION:
  # - All API calls require Bearer token in Authorization header
  # - Use: * def authResult = call read('oauth-token.feature')
  # - Access token: authResult.access_token (NOT authResult.response.access_token)
  #
  # CUSTOMER ID GENERATION:
  # - ALWAYS use: '' + java.util.UUID.randomUUID()
  # - NEVER use: 'test-customer-' + java.util.UUID.randomUUID()
  # - Do NOT add any prefix to the UUID
  #
  # URL STRUCTURE:
  # - Always: Given url 'https://stage.checkout.ingka.com'
  # - Then: And path '/api', retailId, apiVersion, '/endpoint'
  #
  # ============================================================================
