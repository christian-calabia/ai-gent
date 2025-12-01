# Test Scenarios Reference

This file contains test scenario templates for the Checkout API testing agent.

## Available Scenario Types

- cart_flow
- checkout_flow
- customer_flow
- end_to_end

---

## cart_flow

Cart Flow Test Scenario

1. List existing carts (GET /cart/list_carts)
2. Create/Get a cart (GET /cart/get_cart)
3. Add items to cart (POST /cart/add_items)
   - Add product items with article numbers
   - Add service items if available
4. Add coupons (POST /cart/add_coupons)
5. Get updated cart (GET /cart/get_cart)
6. Remove some items (POST /cart/remove_items)
7. Clear cart (POST /cart/clear_cart)

Expected: Cart operations succeed with proper state transitions

---

## checkout_flow

Checkout Flow Test Scenario

1. Get/Create cart with items
2. Create checkout session (POST /checkout_session/create_session)
3. Set customer info (POST /checkout_session/set_customer)
4. Get delivery options (POST /checkout_session/get_delivery_options)
5. Select delivery option (POST /checkout_session/set_delivery_option)
6. Add coupons (POST /checkout_session/add_coupons)
7. Refresh session (POST /checkout_session/refresh_session)
8. Get final session state (GET /checkout_session/get_session)

Expected: Complete checkout session with delivery and pricing

---

## customer_flow

Customer Flow Test Scenario

1. Get customer details (GET /customer/get_customer)
2. Update customer info (PUT /customer/update_customer)
   - Update contact details
   - Update addresses
3. Refresh customer data (POST /customer/refresh_customer)
4. Verify updates (GET /customer/get_customer)

Expected: Customer data persists and updates correctly

---

## end_to_end

End-to-End Test Scenario

1. Customer Management
   - Get/create customer profile
   - Update customer details
   
2. Cart Operations
   - Create cart
   - Add multiple items (furniture, accessories)
   - Add service plans
   - Apply promotional coupons
   
3. Checkout Process
   - Create checkout session from cart
   - Set customer information
   - Get delivery options
   - Select delivery method and time window
   - Apply additional checkout coupons
   
4. Order Intent
   - Create order intent
   - Submit order
   - Verify order creation
   
5. Verification
   - Confirm order status
   - Verify cart cleared
   - Check customer order history

Expected: Complete purchase flow from cart to confirmed order
