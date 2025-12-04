"""
Unit Tests for FastAPI Basics Tutorial
======================================

Tests for the basic FastAPI endpoints including:
- CRUD operations
- Path and query parameters
- Request validation
- Error handling
"""

import pytest
from fastapi.testclient import TestClient
from tutorials.basics.main import app, items_db, item_counter

# Create test client
client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_database():
    """Reset the in-memory database before each test"""
    global items_db, item_counter
    items_db.clear()
    item_counter = 0
    yield
    items_db.clear()
    item_counter = 0

class TestBasicEndpoints:
    """Test basic endpoints"""
    
    def test_root_endpoint(self):
        """Test the root endpoint returns welcome message"""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
        assert "Welcome" in response.json()["message"]
    
    def test_hello_endpoint(self):
        """Test the hello endpoint with name parameter"""
        response = client.get("/hello/John")
        assert response.status_code == 200
        assert response.json()["message"] == "Hello, John!"
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

class TestItemCRUD:
    """Test Item CRUD operations"""
    
    def test_create_item(self):
        """Test creating a new item"""
        item_data = {
            "name": "Test Item",
            "description": "A test item",
            "price": 29.99,
            "tax": 5.0,
            "tags": ["test", "sample"]
        }
        
        response = client.post("/items/", json=item_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["name"] == item_data["name"]
        assert data["price"] == item_data["price"]
        assert "id" in data
        assert "created_at" in data
    
    def test_create_item_validation_error(self):
        """Test item creation with invalid data"""
        # Price must be greater than 0
        item_data = {
            "name": "Invalid Item",
            "price": -10.0
        }
        
        response = client.post("/items/", json=item_data)
        assert response.status_code == 422  # Validation error
    
    def test_read_item(self):
        """Test reading an item by ID"""
        # First create an item
        item_data = {
            "name": "Test Item",
            "price": 19.99
        }
        create_response = client.post("/items/", json=item_data)
        item_id = create_response.json()["id"]
        
        # Then read it
        response = client.get(f"/items/{item_id}")
        assert response.status_code == 200
        assert response.json()["name"] == item_data["name"]
    
    def test_read_nonexistent_item(self):
        """Test reading an item that doesn't exist"""
        response = client.get("/items/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_item(self):
        """Test updating an existing item"""
        # Create item
        item_data = {
            "name": "Original Name",
            "price": 10.0
        }
        create_response = client.post("/items/", json=item_data)
        item_id = create_response.json()["id"]
        
        # Update item
        updated_data = {
            "name": "Updated Name",
            "price": 15.0
        }
        response = client.put(f"/items/{item_id}", json=updated_data)
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"
        assert response.json()["price"] == 15.0
    
    def test_delete_item(self):
        """Test deleting an item"""
        # Create item
        item_data = {
            "name": "To Delete",
            "price": 5.0
        }
        create_response = client.post("/items/", json=item_data)
        item_id = create_response.json()["id"]
        
        # Delete item
        response = client.delete(f"/items/{item_id}")
        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"].lower()
        
        # Verify it's deleted
        get_response = client.get(f"/items/{item_id}")
        assert get_response.status_code == 404

class TestSearchAndPagination:
    """Test search and pagination functionality"""
    
    def test_search_without_query(self):
        """Test search endpoint without query parameter"""
        response = client.get("/search/")
        assert response.status_code == 200
        assert "items" in response.json()
    
    def test_search_with_query(self):
        """Test search with query parameter"""
        # Create some items
        client.post("/items/", json={"name": "Apple", "price": 1.0})
        client.post("/items/", json={"name": "Banana", "price": 2.0})
        client.post("/items/", json={"name": "Apple Pie", "price": 5.0})
        
        # Search for "apple"
        response = client.get("/search/?q=apple")
        assert response.status_code == 200
        
        data = response.json()
        assert data["total"] == 2  # Should find 2 items with "apple"
    
    def test_pagination(self):
        """Test pagination parameters"""
        # Create multiple items
        for i in range(15):
            client.post("/items/", json={"name": f"Item {i}", "price": float(i)})
        
        # Test skip and limit
        response = client.get("/search/?skip=5&limit=5")
        assert response.status_code == 200
        
        data = response.json()
        assert data["skip"] == 5
        assert data["limit"] == 5
        assert len(data["items"]) == 5

class TestUserEndpoints:
    """Test user-related endpoints"""
    
    def test_create_user(self):
        """Test creating a user profile"""
        user_data = {
            "username": "johndoe",
            "email": "john@example.com",
            "full_name": "John Doe",
            "age": 30
        }
        
        response = client.post("/users/", json=user_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["user"]["username"] == user_data["username"]
        assert data["user"]["email"] == user_data["email"]
    
    def test_create_user_validation(self):
        """Test user creation with invalid data"""
        # Username too short
        user_data = {
            "username": "ab",  # Min length is 3
            "email": "test@example.com"
        }
        
        response = client.post("/users/", json=user_data)
        assert response.status_code == 422

class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_invalid_item_id_type(self):
        """Test with invalid item ID type"""
        response = client.get("/items/invalid")
        assert response.status_code == 422  # Validation error
    
    def test_query_parameter_validation(self):
        """Test query parameter validation"""
        # Limit too high
        response = client.get("/search/?limit=1000")
        assert response.status_code == 422
        
        # Skip negative
        response = client.get("/search/?skip=-1")
        assert response.status_code == 422
    
    def test_missing_required_fields(self):
        """Test creating item without required fields"""
        response = client.post("/items/", json={})
        assert response.status_code == 422

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
