#!/usr/bin/env python3
"""
Specific test scenarios as requested in the review request
"""

import requests
import json
from datetime import datetime, timedelta

def run_specific_scenarios():
    base_url = "https://gas-booking-app-2.preview.emergentagent.com/api"
    print("🔍 Running Specific Test Scenarios from Review Request")
    print("=" * 60)
    
    # Test API root endpoint
    print("\n1. Testing API Base URL...")
    response = requests.get(f"{base_url}/")
    print(f"✅ API Root Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # 1. Authentication Flow
    print("\n2. Authentication Flow...")
    
    # Register new customer with exact credentials from review request  
    customer_data = {
        "full_name": "Test Customer",
        "email": "test@example.com",
        "phone": "9876543200",
        "password": "test123",
        "address": "Test Address"
    }
    
    register_response = requests.post(f"{base_url}/auth/register", json=customer_data)
    if register_response.status_code == 200:
        customer_token = register_response.json()["access_token"]
        print("✅ Customer registration successful")
    elif "already registered" in register_response.text:
        # Try login instead
        login_response = requests.post(f"{base_url}/auth/login", json={
            "email": customer_data["email"],
            "password": customer_data["password"]
        })
        if login_response.status_code == 200:
            customer_token = login_response.json()["access_token"]
            print("✅ Customer login successful (user existed)")
        else:
            print("❌ Customer login failed")
            return
    else:
        print(f"❌ Customer registration failed: {register_response.text}")
        return
    
    # Get user profile
    profile_response = requests.get(f"{base_url}/auth/me", 
                                  headers={"Authorization": f"Bearer {customer_token}"})
    if profile_response.status_code == 200:
        print("✅ Get user profile successful")
    else:
        print(f"❌ Get profile failed: {profile_response.text}")
    
    # Update profile
    update_response = requests.put(f"{base_url}/auth/profile",
                                 json={"full_name": "Updated Test Customer"},
                                 headers={"Authorization": f"Bearer {customer_token}"})
    if update_response.status_code == 200:
        print("✅ Update profile successful")
    else:
        print(f"❌ Update profile failed: {update_response.text}")
    
    # Admin login with exact credentials
    admin_response = requests.post(f"{base_url}/auth/login", json={
        "email": "admin@gascylinder.com",
        "password": "admin123"
    })
    if admin_response.status_code == 200:
        admin_token = admin_response.json()["access_token"]
        print("✅ Admin login successful")
    else:
        print(f"❌ Admin login failed: {admin_response.text}")
        return
    
    # 2. Cylinder Prices
    print("\n3. Cylinder Prices...")
    
    # Get all prices
    prices_response = requests.get(f"{base_url}/prices")
    if prices_response.status_code == 200:
        prices = prices_response.json()
        print(f"✅ Get prices successful - Found {len(prices)} prices")
        for price in prices:
            print(f"   {price['cylinder_type']}: ₹{price['price']}")
    else:
        print(f"❌ Get prices failed: {prices_response.text}")
    
    # Admin update 14KG price to 900
    update_price_response = requests.put(f"{base_url}/prices/14KG",
                                       json={"price": 900.0},
                                       headers={"Authorization": f"Bearer {admin_token}"})
    if update_price_response.status_code == 200:
        print("✅ Admin update 14KG price to ₹900 successful")
    else:
        print(f"❌ Update price failed: {update_price_response.text}")
    
    # 4. Coupon System
    print("\n4. Coupon System...")
    
    # Admin create global coupon
    global_coupon = {
        "code": "SAVE100",
        "discount_amount": 100.0,
        "discount_type": "fixed",
        "expiry_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
        "usage_limit": 100,
        "is_active": True,
        "customer_specific": False
    }
    
    coupon_response = requests.post(f"{base_url}/admin/coupons",
                                  json=global_coupon,
                                  headers={"Authorization": f"Bearer {admin_token}"})
    if coupon_response.status_code == 200 or "already exists" in coupon_response.text:
        print("✅ Global coupon SAVE100 created/exists")
    else:
        print(f"❌ Create global coupon failed: {coupon_response.text}")
    
    # Admin create customer-specific coupon
    customer_id = profile_response.json()["id"]
    specific_coupon = {
        "code": "CUSTOMER25",
        "discount_amount": 25.0,
        "discount_type": "fixed",
        "expiry_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
        "usage_limit": 5,
        "is_active": True,
        "customer_specific": True,
        "customer_id": customer_id
    }
    
    specific_response = requests.post(f"{base_url}/admin/coupons",
                                    json=specific_coupon,
                                    headers={"Authorization": f"Bearer {admin_token}"})
    if specific_response.status_code == 200 or "already exists" in specific_response.text:
        print("✅ Customer-specific coupon created/exists")
    else:
        print(f"❌ Create customer coupon failed: {specific_response.text}")
    
    # Customer validate coupon
    validate_response = requests.post(f"{base_url}/coupons/validate",
                                    json={"code": "SAVE100", "order_amount": 1800.0},
                                    headers={"Authorization": f"Bearer {customer_token}"})
    if validate_response.status_code == 200:
        print(f"✅ Coupon validation successful: {validate_response.json()['message']}")
    else:
        print(f"❌ Coupon validation failed: {validate_response.text}")
    
    # 3. Order Flow (Complete End-to-End)
    print("\n5. Complete Order Flow...")
    
    # Customer create order (14KG, quantity 2)
    order_data = {
        "customer_name": "Test Customer",
        "contact_number": "9876543200",
        "delivery_address": "Test Address for delivery",
        "cylinder_type": "14KG",
        "quantity": 2
    }
    
    order_response = requests.post(f"{base_url}/orders",
                                 json=order_data,
                                 headers={"Authorization": f"Bearer {customer_token}"})
    if order_response.status_code == 200:
        order_1_id = order_response.json()["id"]
        print(f"✅ Order 1 created: {order_1_id}, Total: ₹{order_response.json()['total_amount']}")
    else:
        print(f"❌ Order creation failed: {order_response.text}")
        return
    
    # Customer create order with coupon
    order_data_with_coupon = {
        **order_data,
        "coupon_code": "SAVE100"
    }
    
    coupon_order_response = requests.post(f"{base_url}/orders",
                                        json=order_data_with_coupon,
                                        headers={"Authorization": f"Bearer {customer_token}"})
    if coupon_order_response.status_code == 200:
        order_2_id = coupon_order_response.json()["id"]
        discount = coupon_order_response.json()["discount"]
        total = coupon_order_response.json()["total_amount"]
        print(f"✅ Order 2 with coupon created: {order_2_id}, Discount: ₹{discount}, Total: ₹{total}")
    else:
        print(f"❌ Order with coupon failed: {coupon_order_response.text}")
    
    # Customer complete payment for first order
    payment_response = requests.post(f"{base_url}/orders/{order_1_id}/payment",
                                   json={
                                       "order_id": order_1_id,
                                       "payment_method": "upi",
                                       "transaction_id": "upi_12345"
                                   },
                                   headers={"Authorization": f"Bearer {customer_token}"})
    if payment_response.status_code == 200:
        print("✅ Payment completed for Order 1")
    else:
        print(f"❌ Payment failed: {payment_response.text}")
    
    # Customer get my orders
    my_orders_response = requests.get(f"{base_url}/orders/my-orders",
                                    headers={"Authorization": f"Bearer {customer_token}"})
    if my_orders_response.status_code == 200:
        orders = my_orders_response.json()
        print(f"✅ Retrieved {len(orders)} customer orders")
    else:
        print(f"❌ Get my orders failed: {my_orders_response.text}")
    
    # Admin get all orders  
    all_orders_response = requests.get(f"{base_url}/admin/orders",
                                     headers={"Authorization": f"Bearer {admin_token}"})
    if all_orders_response.status_code == 200:
        all_orders = all_orders_response.json()
        print(f"✅ Admin retrieved {len(all_orders)} total orders")
    else:
        print(f"❌ Admin get orders failed: {all_orders_response.text}")
    
    # Admin update order status progression
    status_progression = ["dispatched", "on_the_way", "delivered"]
    for status in status_progression:
        status_response = requests.put(f"{base_url}/admin/orders/{order_1_id}/status",
                                     json={"order_status": status},
                                     headers={"Authorization": f"Bearer {admin_token}"})
        if status_response.status_code == 200:
            print(f"✅ Order status updated to: {status}")
        else:
            print(f"❌ Status update to {status} failed: {status_response.text}")
    
    # 5. Offer System
    print("\n6. Offer System...")
    
    # Admin create offer with banner
    offer_data = {
        "title": "Test Offer",
        "description": "Test offer for backend verification",
        "discount_percentage": 20.0,
        "banner_image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
        "is_active": True,
        "valid_from": datetime.utcnow().isoformat(),
        "valid_to": (datetime.utcnow() + timedelta(days=15)).isoformat()
    }
    
    offer_response = requests.post(f"{base_url}/admin/offers",
                                 json=offer_data,
                                 headers={"Authorization": f"Bearer {admin_token}"})
    if offer_response.status_code == 200:
        print(f"✅ Offer created: {offer_response.json()['title']}")
    else:
        print(f"❌ Create offer failed: {offer_response.text}")
    
    # Get active offers
    active_offers_response = requests.get(f"{base_url}/offers")
    if active_offers_response.status_code == 200:
        offers = active_offers_response.json()
        print(f"✅ Retrieved {len(offers)} active offers")
    else:
        print(f"❌ Get offers failed: {active_offers_response.text}")
    
    print("\n🎉 All scenario testing completed!")

if __name__ == "__main__":
    run_specific_scenarios()