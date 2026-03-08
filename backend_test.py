#!/usr/bin/env python3
"""
Comprehensive Backend Test Suite for Gas Cylinder Booking App
Tests all API endpoints as requested in the review request
"""

import requests
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

class GasCylinderBookingTests:
    def __init__(self):
        # Use the correct API base URL
        self.base_url = "https://gas-booking-app-2.preview.emergentagent.com/api"
        self.customer_token: Optional[str] = None
        self.admin_token: Optional[str] = None
        self.test_results = {}
        self.created_order_ids = []
        self.created_coupon_ids = []
        self.created_offer_ids = []
        
        # Test data
        self.customer_data = {
            "full_name": "John Doe",
            "email": "newcustomer@test.com", 
            "phone": "9876543299",
            "password": "test123",
            "address": "123 Test Street, Test City"
        }
        
        self.admin_credentials = {
            "email": "admin@gascylinder.com",
            "password": "admin123"
        }

    def log_test(self, test_name: str, success: bool, message: str, response_data: Any = None):
        """Log test result"""
        self.test_results[test_name] = {
            "success": success,
            "message": message,
            "response_data": response_data
        }
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")

    def make_request(self, method: str, endpoint: str, data: Dict = None, token: str = None, params: Dict = None) -> tuple:
        """Make HTTP request with error handling"""
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
            
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, params=params, timeout=10)
            elif method.upper() == "POST":
                response = requests.post(url, headers=headers, json=data, timeout=10)
            elif method.upper() == "PUT":
                response = requests.put(url, headers=headers, json=data, timeout=10)
            elif method.upper() == "DELETE":
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                return False, f"Unsupported method: {method}"
                
            return True, response
        except requests.exceptions.RequestException as e:
            return False, f"Network error: {str(e)}"

    # ================== AUTHENTICATION TESTS ==================

    def test_customer_registration(self):
        """Test customer registration"""
        success, response = self.make_request("POST", "/auth/register", self.customer_data)
        
        if not success:
            self.log_test("Customer Registration", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.customer_token = data.get("access_token")
            self.log_test("Customer Registration", True, f"User registered successfully. ID: {data['user']['id']}", data)
            return True
        elif response.status_code == 400 and "already registered" in response.json().get("detail", ""):
            self.log_test("Customer Registration", True, "User already exists (expected)")
            return True
        else:
            self.log_test("Customer Registration", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_customer_login(self):
        """Test customer login"""
        login_data = {
            "email": self.customer_data["email"],
            "password": self.customer_data["password"]
        }
        
        success, response = self.make_request("POST", "/auth/login", login_data)
        
        if not success:
            self.log_test("Customer Login", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.customer_token = data.get("access_token")
            self.log_test("Customer Login", True, f"Login successful. Role: {data['user']['role']}", data)
            return True
        else:
            self.log_test("Customer Login", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_admin_login(self):
        """Test admin login"""
        success, response = self.make_request("POST", "/auth/login", self.admin_credentials)
        
        if not success:
            self.log_test("Admin Login", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.admin_token = data.get("access_token")
            self.log_test("Admin Login", True, f"Admin login successful. Role: {data['user']['role']}", data)
            return True
        else:
            self.log_test("Admin Login", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_get_user_profile(self):
        """Test get user profile"""
        success, response = self.make_request("GET", "/auth/me", token=self.customer_token)
        
        if not success:
            self.log_test("Get User Profile", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Get User Profile", True, f"Profile retrieved for: {data['full_name']}", data)
            return True
        else:
            self.log_test("Get User Profile", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_update_profile(self):
        """Test update user profile"""
        update_data = {
            "full_name": "John Doe Updated",
            "phone": "9876543211"
        }
        
        success, response = self.make_request("PUT", "/auth/profile", update_data, token=self.customer_token)
        
        if not success:
            self.log_test("Update Profile", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Update Profile", True, f"Profile updated: {data['full_name']}", data)
            return True
        else:
            self.log_test("Update Profile", False, f"Status {response.status_code}: {response.text}")
            return False

    # ================== CYLINDER PRICE TESTS ==================

    def test_get_cylinder_prices(self):
        """Test get all cylinder prices"""
        success, response = self.make_request("GET", "/prices")
        
        if not success:
            self.log_test("Get Cylinder Prices", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Get Cylinder Prices", True, f"Retrieved {len(data)} cylinder prices", data)
            return True
        else:
            self.log_test("Get Cylinder Prices", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_admin_update_price(self):
        """Test admin update cylinder price"""
        price_update = {"price": 900.0}
        
        success, response = self.make_request("PUT", "/prices/14KG", price_update, token=self.admin_token)
        
        if not success:
            self.log_test("Admin Update Price", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Admin Update Price", True, f"14KG price updated to ₹{data['price']}", data)
            return True
        else:
            self.log_test("Admin Update Price", False, f"Status {response.status_code}: {response.text}")
            return False

    # ================== COUPON SYSTEM TESTS ==================

    def test_admin_create_global_coupon(self):
        """Test admin create global coupon"""
        coupon_data = {
            "code": "SAVE100",
            "discount_amount": 100.0,
            "discount_type": "fixed",
            "expiry_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
            "usage_limit": 100,
            "is_active": True,
            "customer_specific": False
        }
        
        success, response = self.make_request("POST", "/admin/coupons", coupon_data, token=self.admin_token)
        
        if not success:
            self.log_test("Admin Create Global Coupon", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.created_coupon_ids.append(data["id"])
            self.log_test("Admin Create Global Coupon", True, f"Global coupon created: {data['code']}", data)
            return True
        elif response.status_code == 400 and "already exists" in response.json().get("detail", ""):
            self.log_test("Admin Create Global Coupon", True, "Coupon already exists (expected)")
            return True
        else:
            self.log_test("Admin Create Global Coupon", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_admin_create_customer_specific_coupon(self):
        """Test admin create customer-specific coupon"""
        # Get customer ID first
        success, profile_response = self.make_request("GET", "/auth/me", token=self.customer_token)
        if not success or profile_response.status_code != 200:
            self.log_test("Admin Create Customer Coupon", False, "Could not get customer ID")
            return False
            
        customer_id = profile_response.json()["id"]
        
        coupon_data = {
            "code": "CUSTOMER50",
            "discount_amount": 50.0,
            "discount_type": "fixed",
            "expiry_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
            "usage_limit": 5,
            "is_active": True,
            "customer_specific": True,
            "customer_id": customer_id
        }
        
        success, response = self.make_request("POST", "/admin/coupons", coupon_data, token=self.admin_token)
        
        if not success:
            self.log_test("Admin Create Customer Coupon", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.created_coupon_ids.append(data["id"])
            self.log_test("Admin Create Customer Coupon", True, f"Customer-specific coupon created: {data['code']}", data)
            return True
        elif response.status_code == 400 and "already exists" in response.json().get("detail", ""):
            self.log_test("Admin Create Customer Coupon", True, "Coupon already exists (expected)")
            return True
        else:
            self.log_test("Admin Create Customer Coupon", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_customer_validate_coupon(self):
        """Test customer validate coupon"""
        validate_data = {
            "code": "SAVE100",
            "order_amount": 1000.0
        }
        
        success, response = self.make_request("POST", "/coupons/validate", validate_data, token=self.customer_token)
        
        if not success:
            self.log_test("Customer Validate Coupon", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Customer Validate Coupon", True, f"Coupon valid: {data['message']}", data)
            return True
        else:
            self.log_test("Customer Validate Coupon", False, f"Status {response.status_code}: {response.text}")
            return False

    # ================== ORDER SYSTEM TESTS ==================

    def test_customer_create_order_without_coupon(self):
        """Test customer create order without coupon"""
        order_data = {
            "customer_name": "John Doe",
            "contact_number": "9876543210",
            "delivery_address": "123 Test Street, Test City",
            "cylinder_type": "14KG",
            "quantity": 2
        }
        
        success, response = self.make_request("POST", "/orders", order_data, token=self.customer_token)
        
        if not success:
            self.log_test("Customer Create Order (No Coupon)", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.created_order_ids.append(data["id"])
            self.log_test("Customer Create Order (No Coupon)", True, f"Order created: {data['id']}, Total: ₹{data['total_amount']}", data)
            return True
        else:
            self.log_test("Customer Create Order (No Coupon)", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_customer_create_order_with_coupon(self):
        """Test customer create order with coupon"""
        order_data = {
            "customer_name": "John Doe",
            "contact_number": "9876543210",
            "delivery_address": "123 Test Street, Test City",
            "cylinder_type": "14KG",
            "quantity": 2,
            "coupon_code": "SAVE100"
        }
        
        success, response = self.make_request("POST", "/orders", order_data, token=self.customer_token)
        
        if not success:
            self.log_test("Customer Create Order (With Coupon)", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.created_order_ids.append(data["id"])
            self.log_test("Customer Create Order (With Coupon)", True, f"Order with coupon created: {data['id']}, Discount: ₹{data['discount']}, Total: ₹{data['total_amount']}", data)
            return True
        else:
            self.log_test("Customer Create Order (With Coupon)", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_customer_complete_payment(self):
        """Test customer complete payment"""
        if not self.created_order_ids:
            self.log_test("Customer Complete Payment", False, "No orders available for payment")
            return False
            
        order_id = self.created_order_ids[0]
        payment_data = {
            "order_id": order_id,
            "payment_method": "upi",
            "transaction_id": "txn_123456789"
        }
        
        success, response = self.make_request("POST", f"/orders/{order_id}/payment", payment_data, token=self.customer_token)
        
        if not success:
            self.log_test("Customer Complete Payment", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Customer Complete Payment", True, f"Payment completed for order: {data['order_id']}", data)
            return True
        else:
            self.log_test("Customer Complete Payment", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_customer_get_my_orders(self):
        """Test customer get my orders"""
        success, response = self.make_request("GET", "/orders/my-orders", token=self.customer_token)
        
        if not success:
            self.log_test("Customer Get My Orders", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Customer Get My Orders", True, f"Retrieved {len(data)} orders", data)
            return True
        else:
            self.log_test("Customer Get My Orders", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_admin_get_all_orders(self):
        """Test admin get all orders"""
        success, response = self.make_request("GET", "/admin/orders", token=self.admin_token)
        
        if not success:
            self.log_test("Admin Get All Orders", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Admin Get All Orders", True, f"Retrieved {len(data)} orders", data)
            return True
        else:
            self.log_test("Admin Get All Orders", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_admin_update_order_status(self):
        """Test admin update order status through all stages"""
        if not self.created_order_ids:
            self.log_test("Admin Update Order Status", False, "No orders available for status update")
            return False
            
        order_id = self.created_order_ids[0]
        statuses = ["dispatched", "on_the_way", "delivered"]
        
        for status in statuses:
            status_data = {"order_status": status}
            success, response = self.make_request("PUT", f"/admin/orders/{order_id}/status", status_data, token=self.admin_token)
            
            if not success:
                self.log_test(f"Admin Update Order Status ({status})", False, str(response))
                return False
                
            if response.status_code == 200:
                self.log_test(f"Admin Update Order Status ({status})", True, f"Order status updated to {status}")
            else:
                self.log_test(f"Admin Update Order Status ({status})", False, f"Status {response.status_code}: {response.text}")
                return False
                
        return True

    # ================== OFFER SYSTEM TESTS ==================

    def test_admin_create_offer(self):
        """Test admin create offer"""
        offer_data = {
            "title": "New Year Special",
            "description": "Special discount for New Year celebrations",
            "discount_percentage": 15.0,
            "banner_image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
            "is_active": True,
            "valid_from": datetime.utcnow().isoformat(),
            "valid_to": (datetime.utcnow() + timedelta(days=30)).isoformat()
        }
        
        success, response = self.make_request("POST", "/admin/offers", offer_data, token=self.admin_token)
        
        if not success:
            self.log_test("Admin Create Offer", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.created_offer_ids.append(data["id"])
            self.log_test("Admin Create Offer", True, f"Offer created: {data['title']}", data)
            return True
        else:
            self.log_test("Admin Create Offer", False, f"Status {response.status_code}: {response.text}")
            return False

    def test_get_active_offers(self):
        """Test get active offers"""
        success, response = self.make_request("GET", "/offers")
        
        if not success:
            self.log_test("Get Active Offers", False, str(response))
            return False
            
        if response.status_code == 200:
            data = response.json()
            self.log_test("Get Active Offers", True, f"Retrieved {len(data)} active offers", data)
            return True
        else:
            self.log_test("Get Active Offers", False, f"Status {response.status_code}: {response.text}")
            return False

    # ================== MAIN TEST RUNNER ==================

    def run_all_tests(self):
        """Run comprehensive test suite"""
        print("🚀 Starting Gas Cylinder Booking App Backend Tests")
        print("=" * 60)
        
        # Authentication Flow Tests
        print("\n📋 1. AUTHENTICATION FLOW TESTS")
        self.test_customer_registration()
        self.test_customer_login()
        self.test_get_user_profile()
        self.test_update_profile()
        self.test_admin_login()
        
        # Cylinder Price Tests
        print("\n💰 2. CYLINDER PRICE TESTS")
        self.test_get_cylinder_prices()
        self.test_admin_update_price()
        
        # Coupon System Tests
        print("\n🎫 3. COUPON SYSTEM TESTS")
        self.test_admin_create_global_coupon()
        self.test_admin_create_customer_specific_coupon()
        self.test_customer_validate_coupon()
        
        # Order Flow Tests
        print("\n📦 4. ORDER FLOW TESTS")
        self.test_customer_create_order_without_coupon()
        self.test_customer_create_order_with_coupon()
        self.test_customer_complete_payment()
        self.test_customer_get_my_orders()
        self.test_admin_get_all_orders()
        self.test_admin_update_order_status()
        
        # Offer System Tests
        print("\n🎁 5. OFFER SYSTEM TESTS")
        self.test_admin_create_offer()
        self.test_get_active_offers()
        
        # Summary
        self.print_summary()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results.values() if result["success"])
        failed = len(self.test_results) - passed
        
        print(f"Total Tests: {len(self.test_results)}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"Success Rate: {(passed/len(self.test_results)*100):.1f}%")
        
        if failed > 0:
            print("\n❌ FAILED TESTS:")
            for name, result in self.test_results.items():
                if not result["success"]:
                    print(f"  • {name}: {result['message']}")
        
        print("\n🎉 Backend testing completed!")
        
        return passed, failed

if __name__ == "__main__":
    tester = GasCylinderBookingTests()
    tester.run_all_tests()