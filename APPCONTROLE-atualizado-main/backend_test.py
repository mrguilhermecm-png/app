#!/usr/bin/env python3
"""
Budget Master Backend API Test Suite
Tests all backend endpoints for the Budget Master internal control system
"""

import requests
import json
import os
from datetime import datetime, timedelta
import sys

# Get backend URL from environment
BACKEND_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://budget-master-299.preview.emergentagent.com')
API_BASE = f"{BACKEND_URL}/api"

class BudgetMasterTester:
    def __init__(self):
        self.admin_token = None
        self.user_token = None
        self.admin_user = None
        self.regular_user = None
        self.test_results = []
        self.created_items = {
            'operational_expenses': [],
            'tools': [],
            'additional_expenses': [],
            'notifications': []
        }

    def log_result(self, test_name, success, message="", details=None):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            'test': test_name,
            'status': status,
            'message': message,
            'details': details
        }
        self.test_results.append(result)
        print(f"{status}: {test_name} - {message}")
        if details and not success:
            print(f"   Details: {details}")

    def make_request(self, method, endpoint, data=None, token=None, params=None):
        """Make HTTP request with proper headers"""
        url = f"{API_BASE}{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if token:
            headers['Authorization'] = f'Bearer {token}'
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, headers=headers, json=data)
            elif method == 'PUT':
                response = requests.put(url, headers=headers, json=data)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)
            
            return response
        except Exception as e:
            return None

    def test_authentication(self):
        """Test authentication endpoints"""
        print("\n=== Testing Authentication ===")
        
        # Test user registration - Admin
        admin_data = {
            "username": "admin_user_2025",
            "password": "SecureAdmin123!",
            "role": "admin"
        }
        
        response = self.make_request('POST', '/auth/register', admin_data)
        if response and response.status_code == 200:
            data = response.json()
            self.admin_token = data['token']
            self.admin_user = data['user']
            self.log_result("Admin Registration", True, f"Admin user created: {self.admin_user['username']}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Admin Registration", False, f"Failed to register admin", error_msg)
            return False

        # Test user registration - Regular User
        user_data = {
            "username": "regular_user_2025",
            "password": "SecureUser123!",
            "role": "user"
        }
        
        response = self.make_request('POST', '/auth/register', user_data)
        if response and response.status_code == 200:
            data = response.json()
            self.user_token = data['token']
            self.regular_user = data['user']
            self.log_result("User Registration", True, f"Regular user created: {self.regular_user['username']}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("User Registration", False, f"Failed to register user", error_msg)
            return False

        # Test login - Admin
        login_data = {
            "username": admin_data['username'],
            "password": admin_data['password']
        }
        
        response = self.make_request('POST', '/auth/login', login_data)
        if response and response.status_code == 200:
            self.log_result("Admin Login", True, "Admin login successful")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Admin Login", False, "Admin login failed", error_msg)

        # Test login - Regular User
        user_login_data = {
            "username": user_data['username'],
            "password": user_data['password']
        }
        
        response = self.make_request('POST', '/auth/login', user_login_data)
        if response and response.status_code == 200:
            self.log_result("User Login", True, "User login successful")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("User Login", False, "User login failed", error_msg)

        # Test get current user - Admin
        response = self.make_request('GET', '/auth/me', token=self.admin_token)
        if response and response.status_code == 200:
            user_info = response.json()
            if user_info['role'] == 'admin':
                self.log_result("Get Admin User Info", True, f"Retrieved admin info: {user_info['username']}")
            else:
                self.log_result("Get Admin User Info", False, "Wrong role returned")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Admin User Info", False, "Failed to get admin info", error_msg)

        # Test get current user - Regular User
        response = self.make_request('GET', '/auth/me', token=self.user_token)
        if response and response.status_code == 200:
            user_info = response.json()
            if user_info['role'] == 'user':
                self.log_result("Get User Info", True, f"Retrieved user info: {user_info['username']}")
            else:
                self.log_result("Get User Info", False, "Wrong role returned")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get User Info", False, "Failed to get user info", error_msg)

        return self.admin_token and self.user_token

    def test_operational_expenses(self):
        """Test operational expenses CRUD operations"""
        print("\n=== Testing Operational Expenses ===")
        
        if not self.admin_token or not self.user_token:
            self.log_result("Operational Expenses Setup", False, "Missing authentication tokens")
            return

        # Test create operational expense - Regular User
        expense_data = {
            "date": "2025-01-15",
            "description": "Office supplies purchase",
            "category": "supplies",
            "amount": 250.75,
            "responsible_person": "John Smith"
        }
        
        response = self.make_request('POST', '/expenses/operational', expense_data, self.user_token)
        if response and response.status_code == 200:
            expense = response.json()
            self.created_items['operational_expenses'].append(expense['id'])
            self.log_result("Create Operational Expense (User)", True, f"Created expense: ${expense['amount']}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Create Operational Expense (User)", False, "Failed to create expense", error_msg)

        # Test create operational expense - Admin
        admin_expense_data = {
            "date": "2025-01-16",
            "description": "Equipment maintenance",
            "category": "maintenance",
            "amount": 500.00,
            "responsible_person": "Admin User"
        }
        
        response = self.make_request('POST', '/expenses/operational', admin_expense_data, self.admin_token)
        if response and response.status_code == 200:
            admin_expense = response.json()
            self.created_items['operational_expenses'].append(admin_expense['id'])
            self.log_result("Create Operational Expense (Admin)", True, f"Created expense: ${admin_expense['amount']}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Create Operational Expense (Admin)", False, "Failed to create expense", error_msg)

        # Test get all operational expenses
        response = self.make_request('GET', '/expenses/operational', token=self.user_token)
        if response and response.status_code == 200:
            expenses = response.json()
            self.log_result("Get Operational Expenses", True, f"Retrieved {len(expenses)} expenses")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Operational Expenses", False, "Failed to get expenses", error_msg)

        # Test get expenses with category filter
        response = self.make_request('GET', '/expenses/operational', token=self.user_token, params={'category': 'supplies'})
        if response and response.status_code == 200:
            filtered_expenses = response.json()
            self.log_result("Get Expenses by Category", True, f"Retrieved {len(filtered_expenses)} supplies expenses")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Expenses by Category", False, "Failed to filter expenses", error_msg)

        # Test update expense - User can update their own
        if self.created_items['operational_expenses']:
            expense_id = self.created_items['operational_expenses'][0]
            update_data = {
                "amount": 275.50,
                "description": "Updated office supplies purchase"
            }
            
            response = self.make_request('PUT', f'/expenses/operational/{expense_id}', update_data, self.user_token)
            if response and response.status_code == 200:
                self.log_result("Update Own Expense (User)", True, "User updated their own expense")
            else:
                error_msg = response.text if response else "No response"
                self.log_result("Update Own Expense (User)", False, "Failed to update own expense", error_msg)

        # Test update expense - Admin can update any
        if len(self.created_items['operational_expenses']) > 1:
            expense_id = self.created_items['operational_expenses'][0]  # User's expense
            update_data = {
                "amount": 300.00
            }
            
            response = self.make_request('PUT', f'/expenses/operational/{expense_id}', update_data, self.admin_token)
            if response and response.status_code == 200:
                self.log_result("Update Any Expense (Admin)", True, "Admin updated user's expense")
            else:
                error_msg = response.text if response else "No response"
                self.log_result("Update Any Expense (Admin)", False, "Failed to update user's expense", error_msg)

        # Test delete expense - User tries to delete admin's expense (should fail)
        if len(self.created_items['operational_expenses']) > 1:
            admin_expense_id = self.created_items['operational_expenses'][1]  # Admin's expense
            
            response = self.make_request('DELETE', f'/expenses/operational/{admin_expense_id}', token=self.user_token)
            if response and response.status_code == 403:
                self.log_result("Delete Admin Expense (User - Should Fail)", True, "User correctly denied access to admin's expense")
            else:
                self.log_result("Delete Admin Expense (User - Should Fail)", False, "User should not be able to delete admin's expense")

    def test_tools_management(self):
        """Test tools management CRUD operations"""
        print("\n=== Testing Tools Management ===")
        
        if not self.admin_token or not self.user_token:
            self.log_result("Tools Management Setup", False, "Missing authentication tokens")
            return

        # Test create tool - Admin only
        tool_data = {
            "name": "Industrial Drill Press",
            "serial_number": "IDP-2025-001",
            "responsible_person": "Workshop Manager",
            "status": "available",
            "acquisition_date": "2025-01-10"
        }
        
        response = self.make_request('POST', '/tools', tool_data, self.admin_token)
        if response and response.status_code == 200:
            tool = response.json()
            self.created_items['tools'].append(tool['id'])
            self.log_result("Create Tool (Admin)", True, f"Created tool: {tool['name']}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Create Tool (Admin)", False, "Failed to create tool", error_msg)

        # Test create tool - Regular User (should fail)
        response = self.make_request('POST', '/tools', tool_data, self.user_token)
        if response and response.status_code == 403:
            self.log_result("Create Tool (User - Should Fail)", True, "User correctly denied tool creation")
        else:
            self.log_result("Create Tool (User - Should Fail)", False, "User should not be able to create tools")

        # Test get all tools - Any authenticated user
        response = self.make_request('GET', '/tools', token=self.user_token)
        if response and response.status_code == 200:
            tools = response.json()
            self.log_result("Get All Tools", True, f"Retrieved {len(tools)} tools")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get All Tools", False, "Failed to get tools", error_msg)

        # Test get tools with status filter
        response = self.make_request('GET', '/tools', token=self.user_token, params={'status': 'available'})
        if response and response.status_code == 200:
            available_tools = response.json()
            self.log_result("Get Available Tools", True, f"Retrieved {len(available_tools)} available tools")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Available Tools", False, "Failed to filter tools", error_msg)

        # Test search tools
        response = self.make_request('GET', '/tools', token=self.user_token, params={'search': 'Drill'})
        if response and response.status_code == 200:
            search_results = response.json()
            self.log_result("Search Tools", True, f"Found {len(search_results)} tools matching 'Drill'")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Search Tools", False, "Failed to search tools", error_msg)

        # Test update tool - Admin only
        if self.created_items['tools']:
            tool_id = self.created_items['tools'][0]
            update_data = {
                "status": "in_use",
                "responsible_person": "John Doe"
            }
            
            response = self.make_request('PUT', f'/tools/{tool_id}', update_data, self.admin_token)
            if response and response.status_code == 200:
                self.log_result("Update Tool (Admin)", True, "Admin updated tool successfully")
            else:
                error_msg = response.text if response else "No response"
                self.log_result("Update Tool (Admin)", False, "Failed to update tool", error_msg)

        # Test update tool - Regular User (should fail)
        if self.created_items['tools']:
            tool_id = self.created_items['tools'][0]
            update_data = {"status": "maintenance"}
            
            response = self.make_request('PUT', f'/tools/{tool_id}', update_data, self.user_token)
            if response and response.status_code == 403:
                self.log_result("Update Tool (User - Should Fail)", True, "User correctly denied tool update")
            else:
                self.log_result("Update Tool (User - Should Fail)", False, "User should not be able to update tools")

    def test_additional_expenses(self):
        """Test additional expenses CRUD operations"""
        print("\n=== Testing Additional Expenses ===")
        
        if not self.admin_token or not self.user_token:
            self.log_result("Additional Expenses Setup", False, "Missing authentication tokens")
            return

        # Test create additional expense - Regular User
        expense_data = {
            "date": "2025-01-15",
            "reason": "Emergency equipment repair",
            "amount": 750.00
        }
        
        response = self.make_request('POST', '/expenses/additional', expense_data, self.user_token)
        if response and response.status_code == 200:
            expense = response.json()
            self.created_items['additional_expenses'].append(expense['id'])
            self.log_result("Create Additional Expense (User)", True, f"Created additional expense: ${expense['amount']}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Create Additional Expense (User)", False, "Failed to create additional expense", error_msg)

        # Test create additional expense - Admin
        admin_expense_data = {
            "date": "2025-01-16",
            "reason": "Unexpected software licensing",
            "amount": 1200.00
        }
        
        response = self.make_request('POST', '/expenses/additional', admin_expense_data, self.admin_token)
        if response and response.status_code == 200:
            admin_expense = response.json()
            self.created_items['additional_expenses'].append(admin_expense['id'])
            self.log_result("Create Additional Expense (Admin)", True, f"Created additional expense: ${admin_expense['amount']}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Create Additional Expense (Admin)", False, "Failed to create additional expense", error_msg)

        # Test get all additional expenses
        response = self.make_request('GET', '/expenses/additional', token=self.user_token)
        if response and response.status_code == 200:
            expenses = response.json()
            self.log_result("Get Additional Expenses", True, f"Retrieved {len(expenses)} additional expenses")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Additional Expenses", False, "Failed to get additional expenses", error_msg)

        # Test get expenses with month filter
        response = self.make_request('GET', '/expenses/additional', token=self.user_token, params={'month': '2025-01'})
        if response and response.status_code == 200:
            monthly_expenses = response.json()
            self.log_result("Get Monthly Additional Expenses", True, f"Retrieved {len(monthly_expenses)} expenses for January 2025")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Monthly Additional Expenses", False, "Failed to filter monthly expenses", error_msg)

        # Test update additional expense - User can update their own
        if self.created_items['additional_expenses']:
            expense_id = self.created_items['additional_expenses'][0]
            update_data = {
                "amount": 800.00,
                "reason": "Updated emergency equipment repair cost"
            }
            
            response = self.make_request('PUT', f'/expenses/additional/{expense_id}', update_data, self.user_token)
            if response and response.status_code == 200:
                self.log_result("Update Own Additional Expense (User)", True, "User updated their own additional expense")
            else:
                error_msg = response.text if response else "No response"
                self.log_result("Update Own Additional Expense (User)", False, "Failed to update own additional expense", error_msg)

    def test_settings(self):
        """Test settings read and update operations"""
        print("\n=== Testing Settings ===")
        
        if not self.admin_token or not self.user_token:
            self.log_result("Settings Setup", False, "Missing authentication tokens")
            return

        # Test get settings - Any authenticated user
        response = self.make_request('GET', '/settings', token=self.user_token)
        if response and response.status_code == 200:
            settings = response.json()
            self.log_result("Get Settings (User)", True, f"Retrieved settings: weekly_limit=${settings.get('weekly_expense_limit', 'N/A')}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Settings (User)", False, "Failed to get settings", error_msg)

        # Test get settings - Admin
        response = self.make_request('GET', '/settings', token=self.admin_token)
        if response and response.status_code == 200:
            settings = response.json()
            self.log_result("Get Settings (Admin)", True, f"Retrieved settings: monthly_limit=${settings.get('monthly_additional_expense_limit', 'N/A')}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Settings (Admin)", False, "Failed to get settings", error_msg)

        # Test update settings - Admin only
        update_data = {
            "weekly_expense_limit": 15000.0,
            "monthly_additional_expense_limit": 8000.0
        }
        
        response = self.make_request('PUT', '/settings', update_data, self.admin_token)
        if response and response.status_code == 200:
            updated_settings = response.json()
            self.log_result("Update Settings (Admin)", True, f"Updated limits: weekly=${updated_settings['weekly_expense_limit']}, monthly=${updated_settings['monthly_additional_expense_limit']}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Update Settings (Admin)", False, "Failed to update settings", error_msg)

        # Test update settings - Regular User (should fail)
        response = self.make_request('PUT', '/settings', update_data, self.user_token)
        if response and response.status_code == 403:
            self.log_result("Update Settings (User - Should Fail)", True, "User correctly denied settings update")
        else:
            self.log_result("Update Settings (User - Should Fail)", False, "User should not be able to update settings")

    def test_notifications(self):
        """Test notifications operations"""
        print("\n=== Testing Notifications ===")
        
        if not self.admin_token or not self.user_token:
            self.log_result("Notifications Setup", False, "Missing authentication tokens")
            return

        # Test get all notifications
        response = self.make_request('GET', '/notifications', token=self.user_token)
        if response and response.status_code == 200:
            notifications = response.json()
            self.log_result("Get All Notifications", True, f"Retrieved {len(notifications)} notifications")
            
            # Store notification IDs for further testing
            if notifications:
                self.created_items['notifications'] = [notif['id'] for notif in notifications[:2]]
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get All Notifications", False, "Failed to get notifications", error_msg)

        # Test get unread notifications only
        response = self.make_request('GET', '/notifications', token=self.user_token, params={'unread_only': True})
        if response and response.status_code == 200:
            unread_notifications = response.json()
            self.log_result("Get Unread Notifications", True, f"Retrieved {len(unread_notifications)} unread notifications")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Unread Notifications", False, "Failed to get unread notifications", error_msg)

        # Test mark notification as read
        if self.created_items['notifications']:
            notification_id = self.created_items['notifications'][0]
            
            response = self.make_request('PUT', f'/notifications/{notification_id}/read', token=self.user_token)
            if response and response.status_code == 200:
                self.log_result("Mark Notification Read", True, "Successfully marked notification as read")
            else:
                error_msg = response.text if response else "No response"
                self.log_result("Mark Notification Read", False, "Failed to mark notification as read", error_msg)

        # Test delete notification
        if len(self.created_items['notifications']) > 1:
            notification_id = self.created_items['notifications'][1]
            
            response = self.make_request('DELETE', f'/notifications/{notification_id}', token=self.user_token)
            if response and response.status_code == 200:
                self.log_result("Delete Notification", True, "Successfully deleted notification")
            else:
                error_msg = response.text if response else "No response"
                self.log_result("Delete Notification", False, "Failed to delete notification", error_msg)

    def test_dashboard_stats(self):
        """Test dashboard statistics endpoint"""
        print("\n=== Testing Dashboard Stats ===")
        
        if not self.admin_token or not self.user_token:
            self.log_result("Dashboard Stats Setup", False, "Missing authentication tokens")
            return

        # Test get dashboard stats - Regular User
        response = self.make_request('GET', '/dashboard/stats', token=self.user_token)
        if response and response.status_code == 200:
            stats = response.json()
            required_fields = [
                'weekly_operational_total', 'weekly_operational_average',
                'monthly_additional_total', 'tools_in_use', 'tools_maintenance',
                'tools_available', 'total_tools', 'category_breakdown'
            ]
            
            missing_fields = [field for field in required_fields if field not in stats]
            if not missing_fields:
                self.log_result("Get Dashboard Stats (User)", True, f"Retrieved complete stats: ${stats['weekly_operational_total']:.2f} weekly, {stats['total_tools']} tools")
            else:
                self.log_result("Get Dashboard Stats (User)", False, f"Missing fields: {missing_fields}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Dashboard Stats (User)", False, "Failed to get dashboard stats", error_msg)

        # Test get dashboard stats - Admin
        response = self.make_request('GET', '/dashboard/stats', token=self.admin_token)
        if response and response.status_code == 200:
            stats = response.json()
            self.log_result("Get Dashboard Stats (Admin)", True, f"Admin retrieved stats: {stats['total_tools']} total tools, limits: weekly=${stats.get('weekly_expense_limit', 'N/A')}")
        else:
            error_msg = response.text if response else "No response"
            self.log_result("Get Dashboard Stats (Admin)", False, "Failed to get dashboard stats", error_msg)

    def test_unauthorized_access(self):
        """Test endpoints without authentication (should fail)"""
        print("\n=== Testing Unauthorized Access ===")
        
        # Test accessing protected endpoint without token (FastAPI HTTPBearer returns 403)
        response = self.make_request('GET', '/auth/me')
        if response and response.status_code == 403:
            self.log_result("Unauthorized Access Protection", True, "Correctly denied access without token (403)")
        else:
            self.log_result("Unauthorized Access Protection", False, f"Expected 403, got {response.status_code if response else 'No response'}")

        # Test with invalid token (JWT validation returns 401)
        response = self.make_request('GET', '/auth/me', token='invalid_token_123')
        if response and response.status_code == 401:
            self.log_result("Invalid Token Protection", True, "Correctly denied access with invalid token (401)")
        else:
            self.log_result("Invalid Token Protection", False, f"Expected 401, got {response.status_code if response else 'No response'}")

    def run_all_tests(self):
        """Run all test suites"""
        print(f"🚀 Starting Budget Master Backend API Tests")
        print(f"📍 Testing against: {API_BASE}")
        print("=" * 60)
        
        # Run test suites in order
        if not self.test_authentication():
            print("❌ Authentication failed - stopping tests")
            return False
            
        self.test_operational_expenses()
        self.test_tools_management()
        self.test_additional_expenses()
        self.test_settings()
        self.test_notifications()
        self.test_dashboard_stats()
        self.test_unauthorized_access()
        
        # Print summary
        self.print_summary()
        return True

    def print_summary(self):
        """Print test results summary"""
        print("\n" + "=" * 60)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if "✅ PASS" in result['status'])
        failed = sum(1 for result in self.test_results if "❌ FAIL" in result['status'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"Success Rate: {(passed/total*100):.1f}%")
        
        if failed > 0:
            print(f"\n❌ FAILED TESTS:")
            for result in self.test_results:
                if "❌ FAIL" in result['status']:
                    print(f"   • {result['test']}: {result['message']}")
                    if result['details']:
                        print(f"     Details: {result['details']}")
        
        print("\n" + "=" * 60)

if __name__ == "__main__":
    print("Budget Master Backend API Test Suite")
    print(f"Backend URL: {API_BASE}")
    
    tester = BudgetMasterTester()
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)