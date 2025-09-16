#!/usr/bin/env python3
"""
Backend API Testing for Gastritis Diet App
Tests all backend endpoints with realistic gastritis patient data
"""

import requests
import json
from datetime import datetime, date
import time

# Backend URL from frontend environment
BACKEND_URL = "https://gastro-meal-guide.preview.emergentagent.com/api"

class GastritisAPITester:
    def __init__(self):
        self.session = requests.Session()
        self.test_results = {}
        
    def log_test(self, test_name, success, details=""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        self.test_results[test_name] = {"success": success, "details": details}
        
    def test_health_endpoints(self):
        """Test basic health check endpoints"""
        print("\n=== Testing Health Endpoints ===")
        
        # Test root endpoint
        try:
            response = self.session.get(f"{BACKEND_URL}/")
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "status" in data:
                    self.log_test("Root endpoint (/api/)", True, f"Response: {data}")
                else:
                    self.log_test("Root endpoint (/api/)", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Root endpoint (/api/)", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Root endpoint (/api/)", False, f"Exception: {str(e)}")
            
        # Test health endpoint
        try:
            response = self.session.get(f"{BACKEND_URL}/health")
            if response.status_code == 200:
                data = response.json()
                if "status" in data and "timestamp" in data:
                    self.log_test("Health endpoint (/api/health)", True, f"Response: {data}")
                else:
                    self.log_test("Health endpoint (/api/health)", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Health endpoint (/api/health)", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Health endpoint (/api/health)", False, f"Exception: {str(e)}")
    
    def test_user_profile_management(self):
        """Test user profile creation and retrieval"""
        print("\n=== Testing User Profile Management ===")
        
        # Test profile creation
        profile_data = {
            "name": "Maria Rodriguez",
            "age": 45,
            "gastritis_severity": "moderate",
            "food_allergies": ["shellfish", "nuts"],
            "dietary_restrictions": ["gluten-free"],
            "preferred_foods": ["rice", "chicken", "bananas", "oatmeal"],
            "disliked_foods": ["spicy food", "citrus fruits", "tomatoes"]
        }
        
        try:
            response = self.session.post(f"{BACKEND_URL}/profile", json=profile_data)
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "name" in data and data["name"] == profile_data["name"]:
                    self.log_test("Create user profile", True, f"Profile created with ID: {data['id']}")
                else:
                    self.log_test("Create user profile", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Create user profile", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Create user profile", False, f"Exception: {str(e)}")
            
        # Test profile retrieval
        try:
            response = self.session.get(f"{BACKEND_URL}/profile")
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "name" in data and "gastritis_severity" in data:
                    self.log_test("Get user profile", True, f"Profile retrieved: {data['name']}, severity: {data['gastritis_severity']}")
                else:
                    self.log_test("Get user profile", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Get user profile", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Get user profile", False, f"Exception: {str(e)}")
    
    def test_meal_recommendations(self):
        """Test AI-powered meal recommendation endpoints"""
        print("\n=== Testing Meal Recommendations ===")
        
        meal_types = ["breakfast", "lunch", "dinner", "snack"]
        
        for meal_type in meal_types:
            try:
                request_data = {
                    "meal_type": meal_type,
                    "preferences": {
                        "avoid_dairy": False,
                        "low_sodium": True,
                        "preparation_time": "quick"
                    }
                }
                
                response = self.session.post(f"{BACKEND_URL}/recommendations/{meal_type}", json=request_data)
                if response.status_code == 200:
                    data = response.json()
                    required_fields = ["id", "foods", "recipe", "calories", "gastritis_score", "preparation_time"]
                    if all(field in data for field in required_fields):
                        ai_status = "AI-generated" if data.get("ai_generated", False) else "Fallback"
                        self.log_test(f"Get {meal_type} recommendation", True, 
                                    f"{ai_status}, Foods: {data['foods'][:2]}..., Gastritis score: {data['gastritis_score']}")
                    else:
                        missing_fields = [field for field in required_fields if field not in data]
                        self.log_test(f"Get {meal_type} recommendation", False, f"Missing fields: {missing_fields}")
                else:
                    self.log_test(f"Get {meal_type} recommendation", False, f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_test(f"Get {meal_type} recommendation", False, f"Exception: {str(e)}")
                
        # Test meal history
        try:
            response = self.session.get(f"{BACKEND_URL}/recommendations/history")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get meal history", True, f"Retrieved {len(data)} meal recommendations")
                else:
                    self.log_test("Get meal history", False, f"Expected list, got: {type(data)}")
            else:
                self.log_test("Get meal history", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Get meal history", False, f"Exception: {str(e)}")
    
    def test_food_tracking(self):
        """Test food tracking endpoints"""
        print("\n=== Testing Food Tracking ===")
        
        # Test food tracking creation
        tracking_data = {
            "meal_type": "breakfast",
            "foods_consumed": ["oatmeal", "banana", "chamomile tea"],
            "portion_size": "1 bowl, 1 medium banana, 1 cup",
            "notes": "Felt good after eating, no stomach discomfort"
        }
        
        try:
            response = self.session.post(f"{BACKEND_URL}/food-tracking", json=tracking_data)
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "foods_consumed" in data:
                    self.log_test("Track food consumption", True, f"Tracked: {data['foods_consumed']}")
                else:
                    self.log_test("Track food consumption", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Track food consumption", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Track food consumption", False, f"Exception: {str(e)}")
            
        # Test food tracking retrieval
        try:
            response = self.session.get(f"{BACKEND_URL}/food-tracking")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get food tracking history", True, f"Retrieved {len(data)} tracking records")
                else:
                    self.log_test("Get food tracking history", False, f"Expected list, got: {type(data)}")
            else:
                self.log_test("Get food tracking history", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Get food tracking history", False, f"Exception: {str(e)}")
    
    def test_symptom_logging(self):
        """Test symptom logging endpoints"""
        print("\n=== Testing Symptom Logging ===")
        
        # Test symptom logging
        symptom_data = {
            "symptoms": {
                "stomach_pain": "mild",
                "bloating": "moderate",
                "nausea": "none"
            },
            "triggers": ["spicy food from yesterday"],
            "notes": "Pain started 2 hours after eating spicy food yesterday evening"
        }
        
        try:
            response = self.session.post(f"{BACKEND_URL}/symptoms", json=symptom_data)
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "symptoms" in data:
                    self.log_test("Log symptoms", True, f"Logged symptoms: {list(data['symptoms'].keys())}")
                else:
                    self.log_test("Log symptoms", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Log symptoms", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Log symptoms", False, f"Exception: {str(e)}")
            
        # Test symptom history retrieval
        try:
            response = self.session.get(f"{BACKEND_URL}/symptoms")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get symptom history", True, f"Retrieved {len(data)} symptom records")
                else:
                    self.log_test("Get symptom history", False, f"Expected list, got: {type(data)}")
            else:
                self.log_test("Get symptom history", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Get symptom history", False, f"Exception: {str(e)}")
    
    def test_shopping_lists(self):
        """Test shopping list endpoints"""
        print("\n=== Testing Shopping Lists ===")
        
        # Test shopping list creation
        shopping_data = {
            "name": "Weekly Gastritis-Friendly Groceries",
            "items": [
                {"name": "oatmeal", "quantity": "2 boxes", "category": "grains", "checked": False},
                {"name": "bananas", "quantity": "1 bunch", "category": "fruits", "checked": False},
                {"name": "chicken breast", "quantity": "2 lbs", "category": "protein", "checked": False},
                {"name": "white rice", "quantity": "1 bag", "category": "grains", "checked": False}
            ]
        }
        
        try:
            response = self.session.post(f"{BACKEND_URL}/shopping-lists", json=shopping_data)
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "items" in data:
                    self.log_test("Create shopping list", True, f"Created list with {len(data['items'])} items")
                else:
                    self.log_test("Create shopping list", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Create shopping list", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Create shopping list", False, f"Exception: {str(e)}")
            
        # Test shopping list retrieval
        try:
            response = self.session.get(f"{BACKEND_URL}/shopping-lists")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get shopping lists", True, f"Retrieved {len(data)} shopping lists")
                else:
                    self.log_test("Get shopping lists", False, f"Expected list, got: {type(data)}")
            else:
                self.log_test("Get shopping lists", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Get shopping lists", False, f"Exception: {str(e)}")
            
        # Test auto-generate shopping list from meals
        try:
            response = self.session.post(f"{BACKEND_URL}/shopping-lists/generate")
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "items" in data:
                    self.log_test("Auto-generate shopping list", True, f"Generated list with {len(data['items'])} items from recent meals")
                else:
                    self.log_test("Auto-generate shopping list", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Auto-generate shopping list", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Auto-generate shopping list", False, f"Exception: {str(e)}")
    
    def test_educational_content(self):
        """Test educational content endpoint"""
        print("\n=== Testing Educational Content ===")
        
        try:
            response = self.session.get(f"{BACKEND_URL}/education")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    # Check if content has required fields
                    first_item = data[0]
                    required_fields = ["id", "title", "content", "category"]
                    if all(field in first_item for field in required_fields):
                        self.log_test("Get educational content", True, f"Retrieved {len(data)} educational articles")
                    else:
                        missing_fields = [field for field in required_fields if field not in first_item]
                        self.log_test("Get educational content", False, f"Missing fields in content: {missing_fields}")
                else:
                    self.log_test("Get educational content", False, f"Expected non-empty list, got: {data}")
            else:
                self.log_test("Get educational content", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Get educational content", False, f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend API tests"""
        print("🧪 Starting Gastritis Diet App Backend API Tests")
        print(f"🌐 Testing against: {BACKEND_URL}")
        print("=" * 60)
        
        # Test in priority order: high first
        self.test_health_endpoints()
        self.test_user_profile_management()  # High priority
        self.test_meal_recommendations()     # High priority - AI integration
        
        # Medium priority tests
        self.test_food_tracking()
        self.test_symptom_logging()
        self.test_shopping_lists()
        
        # Low priority tests
        self.test_educational_content()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results.values() if result["success"])
        total = len(self.test_results)
        
        print(f"✅ Passed: {passed}/{total}")
        print(f"❌ Failed: {total - passed}/{total}")
        
        if total - passed > 0:
            print("\n🚨 FAILED TESTS:")
            for test_name, result in self.test_results.items():
                if not result["success"]:
                    print(f"   ❌ {test_name}: {result['details']}")
        
        print(f"\n🎯 Success Rate: {(passed/total)*100:.1f}%")
        
        return self.test_results

if __name__ == "__main__":
    tester = GastritisAPITester()
    results = tester.run_all_tests()