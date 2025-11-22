#!/usr/bin/env python3
"""
Backend API Testing for Getlodges Accommodation App
Tests all backend endpoints with realistic data
"""

import requests
import json
import sys
from datetime import datetime, timedelta
import base64

# Get backend URL from frontend env
BACKEND_URL = "https://roommate-hub-12.preview.emergentagent.com/api"

class GetlodgesAPITester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.session = requests.Session()
        self.landlord_user = None
        self.tenant_user = None
        self.property_id = None
        self.favorite_id = None
        self.message_id = None
        
    def log(self, message, level="INFO"):
        """Log test messages"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {level}: {message}")
        
    def test_user_registration(self):
        """Test user registration for both landlord and tenant"""
        self.log("Testing User Registration...")
        
        # Test landlord registration
        landlord_data = {
            "email": "landlord1@test.com",
            "password": "SecurePass123!",
            "name": "John Smith",
            "phone": "+44 7700 900123",
            "userType": "landlord"
        }
        
        try:
            response = self.session.post(f"{self.base_url}/auth/register", json=landlord_data)
            if response.status_code == 200:
                self.landlord_user = response.json()["user"]
                self.log(f"✅ Landlord registration successful: {self.landlord_user['name']}")
            else:
                self.log(f"❌ Landlord registration failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Landlord registration error: {str(e)}", "ERROR")
            return False
            
        # Test tenant registration
        tenant_data = {
            "email": "tenant1@test.com", 
            "password": "SecurePass456!",
            "name": "Sarah Johnson",
            "phone": "+44 7700 900456",
            "userType": "tenant"
        }
        
        try:
            response = self.session.post(f"{self.base_url}/auth/register", json=tenant_data)
            if response.status_code == 200:
                self.tenant_user = response.json()["user"]
                self.log(f"✅ Tenant registration successful: {self.tenant_user['name']}")
                return True
            else:
                self.log(f"❌ Tenant registration failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Tenant registration error: {str(e)}", "ERROR")
            return False
    
    def test_user_login(self):
        """Test user login for both users"""
        self.log("Testing User Login...")
        
        # Test landlord login
        landlord_login = {
            "email": "landlord1@test.com",
            "password": "SecurePass123!"
        }
        
        try:
            response = self.session.post(f"{self.base_url}/auth/login", json=landlord_login)
            if response.status_code == 200:
                user_data = response.json()["user"]
                self.log(f"✅ Landlord login successful: {user_data['name']}")
            else:
                self.log(f"❌ Landlord login failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Landlord login error: {str(e)}", "ERROR")
            return False
            
        # Test tenant login
        tenant_login = {
            "email": "tenant1@test.com",
            "password": "SecurePass456!"
        }
        
        try:
            response = self.session.post(f"{self.base_url}/auth/login", json=tenant_login)
            if response.status_code == 200:
                user_data = response.json()["user"]
                self.log(f"✅ Tenant login successful: {user_data['name']}")
                return True
            else:
                self.log(f"❌ Tenant login failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Tenant login error: {str(e)}", "ERROR")
            return False
    
    def test_create_property(self):
        """Test creating a property as landlord"""
        self.log("Testing Property Creation...")
        
        if not self.landlord_user:
            self.log("❌ No landlord user available for property creation", "ERROR")
            return False
            
        # Create sample base64 image (small 1x1 pixel PNG)
        sample_image = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
        
        property_data = {
            "title": "Beautiful 2-Bedroom Flat in Central London",
            "description": "Spacious and modern 2-bedroom flat located in the heart of London. Perfect for professionals or students. Close to transport links and amenities.",
            "price": 1200.0,
            "location": "123 Oxford Street, London W1D 2HX",
            "city": "London",
            "roomType": "flat",
            "amenities": ["WiFi", "Washing Machine", "Central Heating", "Furnished", "Kitchen"],
            "images": [sample_image],
            "availableFrom": "2024-02-01",
            "furnished": True,
            "billsIncluded": False,
            "deposit": 1200.0,
            "minimumStay": "6 months"
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/properties",
                json=property_data,
                params={"owner_id": self.landlord_user["id"]}
            )
            if response.status_code == 200:
                self.property_id = response.json()["propertyId"]
                self.log(f"✅ Property created successfully: {self.property_id}")
                return True
            else:
                self.log(f"❌ Property creation failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Property creation error: {str(e)}", "ERROR")
            return False
    
    def test_get_all_properties(self):
        """Test getting all properties"""
        self.log("Testing Get All Properties...")
        
        try:
            response = self.session.get(f"{self.base_url}/properties")
            if response.status_code == 200:
                properties = response.json()["properties"]
                self.log(f"✅ Retrieved {len(properties)} properties")
                if len(properties) > 0:
                    self.log(f"   First property: {properties[0]['title']}")
                return True
            else:
                self.log(f"❌ Get properties failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Get properties error: {str(e)}", "ERROR")
            return False
    
    def test_get_single_property(self):
        """Test getting single property details"""
        self.log("Testing Get Single Property...")
        
        if not self.property_id:
            self.log("❌ No property ID available for single property test", "ERROR")
            return False
            
        try:
            response = self.session.get(f"{self.base_url}/properties/{self.property_id}")
            if response.status_code == 200:
                property_data = response.json()
                self.log(f"✅ Retrieved property: {property_data['title']}")
                self.log(f"   Owner: {property_data['ownerName']}")
                self.log(f"   Price: £{property_data['price']}")
                return True
            else:
                self.log(f"❌ Get single property failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Get single property error: {str(e)}", "ERROR")
            return False
    
    def test_property_filters(self):
        """Test property filtering"""
        self.log("Testing Property Filters...")
        
        # Test city filter
        try:
            response = self.session.get(f"{self.base_url}/properties", params={"city": "London"})
            if response.status_code == 200:
                properties = response.json()["properties"]
                self.log(f"✅ City filter (London): {len(properties)} properties")
            else:
                self.log(f"❌ City filter failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ City filter error: {str(e)}", "ERROR")
            return False
            
        # Test price range filter
        try:
            response = self.session.get(f"{self.base_url}/properties", params={"min_price": 1000, "max_price": 1500})
            if response.status_code == 200:
                properties = response.json()["properties"]
                self.log(f"✅ Price filter (£1000-£1500): {len(properties)} properties")
            else:
                self.log(f"❌ Price filter failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Price filter error: {str(e)}", "ERROR")
            return False
            
        # Test room type filter
        try:
            response = self.session.get(f"{self.base_url}/properties", params={"room_type": "flat"})
            if response.status_code == 200:
                properties = response.json()["properties"]
                self.log(f"✅ Room type filter (flat): {len(properties)} properties")
                return True
            else:
                self.log(f"❌ Room type filter failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Room type filter error: {str(e)}", "ERROR")
            return False
    
    def test_add_to_favorites(self):
        """Test adding property to favorites"""
        self.log("Testing Add to Favorites...")
        
        if not self.tenant_user or not self.property_id:
            self.log("❌ Missing tenant user or property ID for favorites test", "ERROR")
            return False
            
        favorite_data = {
            "propertyId": self.property_id
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/favorites",
                json=favorite_data,
                params={"user_id": self.tenant_user["id"]}
            )
            if response.status_code == 200:
                self.favorite_id = response.json()["favoriteId"]
                self.log(f"✅ Added to favorites: {self.favorite_id}")
                return True
            else:
                self.log(f"❌ Add to favorites failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Add to favorites error: {str(e)}", "ERROR")
            return False
    
    def test_get_favorites(self):
        """Test getting user's favorites"""
        self.log("Testing Get Favorites...")
        
        if not self.tenant_user:
            self.log("❌ No tenant user available for favorites test", "ERROR")
            return False
            
        try:
            response = self.session.get(
                f"{self.base_url}/favorites",
                params={"user_id": self.tenant_user["id"]}
            )
            if response.status_code == 200:
                favorites = response.json()["favorites"]
                self.log(f"✅ Retrieved {len(favorites)} favorites")
                if len(favorites) > 0:
                    self.log(f"   First favorite: {favorites[0]['title']}")
                return True
            else:
                self.log(f"❌ Get favorites failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Get favorites error: {str(e)}", "ERROR")
            return False
    
    def test_send_message(self):
        """Test sending messages"""
        self.log("Testing Send Message...")
        
        if not self.tenant_user or not self.landlord_user or not self.property_id:
            self.log("❌ Missing users or property ID for messaging test", "ERROR")
            return False
            
        message_data = {
            "receiverId": self.landlord_user["id"],
            "propertyId": self.property_id,
            "message": "Hi! I'm interested in viewing this property. When would be a good time to arrange a viewing?"
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/messages",
                json=message_data,
                params={"sender_id": self.tenant_user["id"]}
            )
            if response.status_code == 200:
                self.message_id = response.json()["messageId"]
                self.log(f"✅ Message sent: {self.message_id}")
                return True
            else:
                self.log(f"❌ Send message failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Send message error: {str(e)}", "ERROR")
            return False
    
    def test_get_messages(self):
        """Test getting messages between users"""
        self.log("Testing Get Messages...")
        
        if not self.tenant_user or not self.landlord_user or not self.property_id:
            self.log("❌ Missing users or property ID for get messages test", "ERROR")
            return False
            
        try:
            response = self.session.get(
                f"{self.base_url}/messages",
                params={
                    "user_id": self.tenant_user["id"],
                    "other_user_id": self.landlord_user["id"],
                    "property_id": self.property_id
                }
            )
            if response.status_code == 200:
                messages = response.json()["messages"]
                self.log(f"✅ Retrieved {len(messages)} messages")
                if len(messages) > 0:
                    self.log(f"   Latest message: {messages[-1]['message'][:50]}...")
                return True
            else:
                self.log(f"❌ Get messages failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Get messages error: {str(e)}", "ERROR")
            return False
    
    def test_get_conversations(self):
        """Test getting conversations"""
        self.log("Testing Get Conversations...")
        
        if not self.landlord_user:
            self.log("❌ No landlord user available for conversations test", "ERROR")
            return False
            
        try:
            response = self.session.get(
                f"{self.base_url}/messages/conversations",
                params={"user_id": self.landlord_user["id"]}
            )
            if response.status_code == 200:
                conversations = response.json()["conversations"]
                self.log(f"✅ Retrieved {len(conversations)} conversations")
                if len(conversations) > 0:
                    self.log(f"   First conversation with: {conversations[0]['userName']}")
                return True
            else:
                self.log(f"❌ Get conversations failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Get conversations error: {str(e)}", "ERROR")
            return False
    
    def test_update_user_profile(self):
        """Test updating user profile"""
        self.log("Testing Update User Profile...")
        
        if not self.tenant_user:
            self.log("❌ No tenant user available for profile update test", "ERROR")
            return False
            
        update_data = {
            "name": "Sarah Johnson-Smith",
            "bio": "Professional looking for a comfortable place in London. Non-smoker, clean and quiet."
        }
        
        try:
            response = self.session.put(
                f"{self.base_url}/users/{self.tenant_user['id']}",
                json=update_data
            )
            if response.status_code == 200:
                updated_user = response.json()["user"]
                self.log(f"✅ Profile updated: {updated_user['name']}")
                self.log(f"   Bio: {updated_user['bio']}")
                return True
            else:
                self.log(f"❌ Update profile failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Update profile error: {str(e)}", "ERROR")
            return False
    
    def test_update_property(self):
        """Test updating property"""
        self.log("Testing Update Property...")
        
        if not self.property_id:
            self.log("❌ No property ID available for property update test", "ERROR")
            return False
            
        update_data = {
            "price": 1150.0,
            "description": "Spacious and modern 2-bedroom flat located in the heart of London. Perfect for professionals or students. Close to transport links and amenities. PRICE REDUCED!"
        }
        
        try:
            response = self.session.put(
                f"{self.base_url}/properties/{self.property_id}",
                json=update_data
            )
            if response.status_code == 200:
                self.log(f"✅ Property updated successfully")
                return True
            else:
                self.log(f"❌ Update property failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Update property error: {str(e)}", "ERROR")
            return False
    
    def test_remove_from_favorites(self):
        """Test removing property from favorites"""
        self.log("Testing Remove from Favorites...")
        
        if not self.tenant_user or not self.property_id:
            self.log("❌ Missing tenant user or property ID for remove favorites test", "ERROR")
            return False
            
        try:
            response = self.session.delete(
                f"{self.base_url}/favorites/{self.property_id}",
                params={"user_id": self.tenant_user["id"]}
            )
            if response.status_code == 200:
                self.log(f"✅ Removed from favorites")
                return True
            else:
                self.log(f"❌ Remove from favorites failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Remove from favorites error: {str(e)}", "ERROR")
            return False
    
    def test_delete_property(self):
        """Test deleting property"""
        self.log("Testing Delete Property...")
        
        if not self.property_id:
            self.log("❌ No property ID available for property deletion test", "ERROR")
            return False
            
        try:
            response = self.session.delete(f"{self.base_url}/properties/{self.property_id}")
            if response.status_code == 200:
                self.log(f"✅ Property deleted successfully")
                return True
            else:
                self.log(f"❌ Delete property failed: {response.status_code} - {response.text}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Delete property error: {str(e)}", "ERROR")
            return False
    
    def run_all_tests(self):
        """Run all backend API tests"""
        self.log("=" * 60)
        self.log("STARTING GETLODGES BACKEND API TESTS")
        self.log("=" * 60)
        
        test_results = {}
        
        # Test sequence as specified in review request
        tests = [
            ("User Registration", self.test_user_registration),
            ("User Login", self.test_user_login),
            ("Create Property", self.test_create_property),
            ("Get All Properties", self.test_get_all_properties),
            ("Get Single Property", self.test_get_single_property),
            ("Property Filters", self.test_property_filters),
            ("Add to Favorites", self.test_add_to_favorites),
            ("Get Favorites", self.test_get_favorites),
            ("Send Message", self.test_send_message),
            ("Get Messages", self.test_get_messages),
            ("Get Conversations", self.test_get_conversations),
            ("Update User Profile", self.test_update_user_profile),
            ("Update Property", self.test_update_property),
            ("Remove from Favorites", self.test_remove_from_favorites),
            ("Delete Property", self.test_delete_property)
        ]
        
        for test_name, test_func in tests:
            self.log(f"\n--- {test_name} ---")
            try:
                result = test_func()
                test_results[test_name] = result
            except Exception as e:
                self.log(f"❌ {test_name} crashed: {str(e)}", "ERROR")
                test_results[test_name] = False
        
        # Summary
        self.log("\n" + "=" * 60)
        self.log("TEST RESULTS SUMMARY")
        self.log("=" * 60)
        
        passed = 0
        failed = 0
        
        for test_name, result in test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            self.log(f"{status}: {test_name}")
            if result:
                passed += 1
            else:
                failed += 1
        
        self.log(f"\nTotal Tests: {len(test_results)}")
        self.log(f"Passed: {passed}")
        self.log(f"Failed: {failed}")
        self.log(f"Success Rate: {(passed/len(test_results)*100):.1f}%")
        
        return test_results

def main():
    """Main function to run tests"""
    tester = GetlodgesAPITester()
    results = tester.run_all_tests()
    
    # Exit with error code if any tests failed
    failed_tests = [name for name, result in results.items() if not result]
    if failed_tests:
        print(f"\n❌ {len(failed_tests)} tests failed")
        sys.exit(1)
    else:
        print(f"\n✅ All tests passed!")
        sys.exit(0)

if __name__ == "__main__":
    main()