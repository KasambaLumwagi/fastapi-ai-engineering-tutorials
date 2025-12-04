"""
Integration Tests for Chatbot API
==================================

End-to-end tests for the chatbot API example.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
from examples.chatbot_api.main import app, conversations, user_requests

client = TestClient(app)

# Test API key
TEST_API_KEY = "demo-key-123"

@pytest.fixture(autouse=True)
def reset_state():
    """Reset state before each test"""
    conversations.clear()
    user_requests.clear()
    yield
    conversations.clear()
    user_requests.clear()

class TestAuthentication:
    """Test API authentication"""
    
    def test_missing_api_key(self):
        """Test request without API key"""
        response = client.post("/chat", json={"message": "Hello"})
        assert response.status_code == 422  # Missing header
    
    def test_invalid_api_key(self):
        """Test request with invalid API key"""
        response = client.post(
            "/chat",
            json={"message": "Hello"},
            headers={"X-API-Key": "invalid-key"}
        )
        assert response.status_code == 401
    
    def test_valid_api_key(self):
        """Test request with valid API key"""
        with patch('examples.chatbot_api.main.client') as mock_client:
            mock_response = Mock()
            mock_response.choices = [Mock()]
            mock_response.choices[0].message.content = "Hello!"
            mock_response.usage.total_tokens = 10
            mock_client.chat.completions.create.return_value = mock_response
            
            response = client.post(
                "/chat",
                json={"message": "Hello"},
                headers={"X-API-Key": TEST_API_KEY}
            )
            assert response.status_code == 200

class TestRateLimiting:
    """Test rate limiting functionality"""
    
    @patch('examples.chatbot_api.main.client')
    def test_rate_limit_enforcement(self, mock_client):
        """Test that rate limiting is enforced"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Response"
        mock_response.usage.total_tokens = 10
        mock_client.chat.completions.create.return_value = mock_response
        
        # Make requests up to the limit
        for i in range(10):
            response = client.post(
                "/chat",
                json={"message": f"Message {i}"},
                headers={"X-API-Key": TEST_API_KEY}
            )
            assert response.status_code == 200
        
        # Next request should be rate limited
        response = client.post(
            "/chat",
            json={"message": "Too many requests"},
            headers={"X-API-Key": TEST_API_KEY}
        )
        assert response.status_code == 429

class TestChatEndpoints:
    """Test chat functionality"""
    
    @patch('examples.chatbot_api.main.client')
    def test_basic_chat(self, mock_client):
        """Test basic chat message"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Hello! How can I help?"
        mock_response.usage.total_tokens = 15
        mock_client.chat.completions.create.return_value = mock_response
        
        response = client.post(
            "/chat",
            json={"message": "Hello"},
            headers={"X-API-Key": TEST_API_KEY}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "conversation_id" in data
        assert "message" in data
        assert "tokens_used" in data
        assert data["tokens_used"] == 15
    
    @patch('examples.chatbot_api.main.client')
    def test_conversation_continuity(self, mock_client):
        """Test that conversations maintain context"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Response"
        mock_response.usage.total_tokens = 10
        mock_client.chat.completions.create.return_value = mock_response
        
        # First message
        response1 = client.post(
            "/chat",
            json={"message": "My name is Alice"},
            headers={"X-API-Key": TEST_API_KEY}
        )
        conversation_id = response1.json()["conversation_id"]
        
        # Second message with same conversation
        response2 = client.post(
            "/chat",
            json={
                "message": "What's my name?",
                "conversation_id": conversation_id
            },
            headers={"X-API-Key": TEST_API_KEY}
        )
        
        assert response2.status_code == 200
        # Verify conversation has multiple messages
        assert len(conversations[conversation_id].messages) > 2

class TestConversationManagement:
    """Test conversation management endpoints"""
    
    @patch('examples.chatbot_api.main.client')
    def test_list_conversations(self, mock_client):
        """Test listing conversations"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Response"
        mock_response.usage.total_tokens = 10
        mock_client.chat.completions.create.return_value = mock_response
        
        # Create some conversations
        for i in range(3):
            client.post(
                "/chat",
                json={"message": f"Message {i}"},
                headers={"X-API-Key": TEST_API_KEY}
            )
        
        # List conversations
        response = client.get(
            "/conversations",
            headers={"X-API-Key": TEST_API_KEY}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert len(data["conversations"]) == 3
    
    @patch('examples.chatbot_api.main.client')
    def test_get_conversation_detail(self, mock_client):
        """Test getting conversation details"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Response"
        mock_response.usage.total_tokens = 10
        mock_client.chat.completions.create.return_value = mock_response
        
        # Create conversation
        chat_response = client.post(
            "/chat",
            json={"message": "Hello"},
            headers={"X-API-Key": TEST_API_KEY}
        )
        conversation_id = chat_response.json()["conversation_id"]
        
        # Get conversation details
        response = client.get(
            f"/conversations/{conversation_id}",
            headers={"X-API-Key": TEST_API_KEY}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "messages" in data
        assert len(data["messages"]) >= 2  # User + assistant
    
    @patch('examples.chatbot_api.main.client')
    def test_delete_conversation(self, mock_client):
        """Test deleting a conversation"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Response"
        mock_response.usage.total_tokens = 10
        mock_client.chat.completions.create.return_value = mock_response
        
        # Create conversation
        chat_response = client.post(
            "/chat",
            json={"message": "Hello"},
            headers={"X-API-Key": TEST_API_KEY}
        )
        conversation_id = chat_response.json()["conversation_id"]
        
        # Delete conversation
        response = client.delete(
            f"/conversations/{conversation_id}",
            headers={"X-API-Key": TEST_API_KEY}
        )
        
        assert response.status_code == 200
        
        # Verify it's deleted
        get_response = client.get(
            f"/conversations/{conversation_id}",
            headers={"X-API-Key": TEST_API_KEY}
        )
        assert get_response.status_code == 404

class TestStatistics:
    """Test statistics endpoint"""
    
    @patch('examples.chatbot_api.main.client')
    def test_stats_endpoint(self, mock_client):
        """Test getting API statistics"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "Response"
        mock_response.usage.total_tokens = 10
        mock_client.chat.completions.create.return_value = mock_response
        
        # Create some conversations
        for i in range(2):
            client.post(
                "/chat",
                json={"message": f"Message {i}"},
                headers={"X-API-Key": TEST_API_KEY}
            )
        
        # Get stats
        response = client.get(
            "/stats",
            headers={"X-API-Key": TEST_API_KEY}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "total_conversations" in data
        assert "total_messages" in data
        assert "total_tokens" in data
        assert data["total_conversations"] == 2

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
