#!/usr/bin/env python3
"""
End-to-end smoke test for SmartEats backend.
Run with: python e2e_test.py
"""

import os
import sys
import requests
import json
from time import sleep

BASE_URL = "http://127.0.0.1:4000/api"

def print_result(test_name, passed, error=None):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {test_name}")
    if error:
        print(f"   Error: {error}")
    return passed


def test_health():
    """Test health endpoint"""
    try:
        resp = requests.get(f"{BASE_URL}/../health", timeout=5)
        return print_result("Health check", resp.status_code == 200)
    except Exception as e:
        return print_result("Health check", False, str(e))


def test_auth():
    """Test auth flow"""
    try:
        # Register
        resp = requests.post(f"{BASE_URL}/auth/register", json={
            "firstName": "Test",
            "lastName": "User",
            "email": f"test{os.urandom(4).hex()}@example.com",
            "password": "password123"
        }, timeout=10)
        
        if resp.status_code != 200:
            return print_result("Register", False, f"Status {resp.status_code}: {resp.text}")
        
        data = resp.json()
        token = data.get("token")
        
        if not token:
            return print_result("Register", False, "No token in response")
        
        if not data.get("onboarding_required"):
            return print_result("Register - onboarding flag", False, "Missing onboarding_required")
        
        print_result("Register", True)
        
        # Login
        resp = requests.post(f"{BASE_URL}/auth/login", json={
            "email": "admin@smarteats.com",
            "password": "admin123"
        }, timeout=10)
        
        data = resp.json()
        admin_token = data.get("token")
        
        return print_result("Login", bool(admin_token)), token, admin_token
    
    except Exception as e:
        return print_result("Auth flow", False, str(e)), None, None


def test_menu(token):
    """Test menu endpoints"""
    try:
        # Get categories
        resp = requests.get(f"{BASE_URL}/menu/categories", timeout=10)
        if resp.status_code != 200:
            return print_result("Get categories", False, f"Status {resp.status_code}")
        
        data = resp.json()
        cats = data.get("data", [])
        
        if len(cats) < 3:
            return print_result("Categories count", False, f"Got {len(cats)}")
        
        print_result("Get categories", True)
        
        # Get items
        resp = requests.get(f"{BASE_URL}/menu/items", timeout=10)
        data = resp.json()
        items = data.get("data", [])
        
        print_result(f"Menu items ({len(items)})", len(items) >= 18)
        
        return True
    
    except Exception as e:
        return print_result("Menu", False, str(e))


def test_orders(token):
    """Test order flow"""
    try:
        # Place order with menu item IDs
        resp = requests.post(f"{BASE_URL}/orders/add", 
            json={
                "items": [{"menu_item_id": 1, "quantity": 2}],
                "delivery_address": "Test Address",
                "delivery_city": "Mumbai",
                "payment_method": "COD"
            },
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if resp.status_code != 201:
            return print_result("Place order", False, f"Status {resp.status_code}: {resp.text}")
        
        data = resp.json()
        order = data.get("data", {}).get("order")
        
        if not order:
            return print_result("Order created", False, "No order in response")
        
        print_result("Place order", True)
        
        # Get order history
        resp = requests.post(f"{BASE_URL}/orders/get",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        return print_result("Get orders", resp.status_code == 200)
    
    except Exception as e:
        return print_result("Orders", False, str(e))


def test_recommendations(token):
    """Test recommendations"""
    try:
        resp = requests.get(f"{BASE_URL}/recommend/personalised",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10
        )
        
        if resp.status_code != 200:
            return print_result("Recommendations", False, f"Status {resp.status_code}")
        
        print_result("Recommendations", True)
        return True
    
    except Exception as e:
        return print_result("Recommendations", False, str(e))


def test_chatbot(token):
    """Test chatbot"""
    try:
        resp = requests.post(f"{BASE_URL}/chat/message",
            json={"message": "What's good for lunch?", "mode": "ask"},
            headers={"Authorization": f"Bearer {token}"},
            timeout=15
        )
        
        if resp.status_code != 200:
            return print_result("Chat message", False, f"Status {resp.status_code}: {resp.text}")
        
        data = resp.json()
        session_id = data.get("session_id")
        
        if not session_id:
            return print_result("Chat session", False, "No session_id")
        
        print_result("Chat message", True)
        
        # Continue conversation
        resp = requests.post(f"{BASE_URL}/chat/message",
            json={"message": "Show me more", "mode": "ask", "session_id": session_id},
            headers={"Authorization": f"Bearer {token}"},
            timeout=15
        )
        
        return print_result("Chat continuation", resp.status_code == 200)
    
    except Exception as e:
        return print_result("Chatbot", False, str(e))


def test_admin(admin_token, customer_token):
    """Test admin endpoints"""
    try:
        # Dashboard as admin
        resp = requests.get(f"{BASE_URL}/admin/dashboard",
            headers={"Authorization": f"Bearer {admin_token}"},
            timeout=10
        )
        
        if resp.status_code != 200:
            return print_result("Admin dashboard", False, f"Status {resp.status_code}")
        
        data = resp.json()
        overview = data.get("data", {}).get("overview", {})
        
        if not overview:
            return print_result("Dashboard data", False, "No overview")
        
        print_result("Admin dashboard", True)
        
        # Try as customer - should fail
        resp = requests.get(f"{BASE_URL}/admin/dashboard",
            headers={"Authorization": f"Bearer {customer_token}"},
            timeout=10
        )
        
        return print_result("Admin access control", resp.status_code == 403)
    
    except Exception as e:
        return print_result("Admin", False, str(e))


def test_cors():
    """Test CORS headers"""
    try:
        resp = requests.options(f"{BASE_URL}/auth/login",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type,Authorization"
            },
            timeout=5
        )
        
        has_cors = "Access-Control-Allow-Origin" in resp.headers
        
        return print_result("CORS headers", has_cors)
    
    except Exception as e:
        return print_result("CORS", False, str(e))


def main():
    print("=" * 50)
    print("SmartEats Backend End-to-End Smoke Test")
    print("=" * 50)
    print()
    
    # Check if server is running
    if not test_health():
        print("\n❌ Server not running. Start with: python run.py")
        sys.exit(1)
    
    print()
    
    # Test auth
    _, customer_token, admin_token = test_auth()
    
    print()
    
    # Test menu
    if customer_token:
        test_menu(customer_token)
        print()
        
        # Test orders
        test_orders(customer_token)
        print()
        
        # Test recommendations
        test_recommendations(customer_token)
        print()
        
        # Test chatbot
        test_chatbot(customer_token)
        print()
    
    # Test admin
    if customer_token and admin_token:
        test_admin(admin_token, customer_token)
        print()
    
    # Test CORS
    test_cors()
    
    print()
    print("=" * 50)
    print("Smoke test complete!")
    print("=" * 50)


if __name__ == "__main__":
    main()
