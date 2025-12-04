"""
Unit Tests for OpenAI Integration
=================================

Tests for OpenAI integration endpoints including:
- Chat completions
- Conversation management
- Text processing
- Error handling
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock
from tutorials.ai_integration.openai_integration import app, conversations
import json

# Create test client
client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_conversations():
    """Reset conversations before each test"""
    conversations.clear()
    yield
    conversations.clear()

@pytest.fixture
def mock_openai_response():
    """Mock OpenAI API response"""
    mock_response = Mock()
    mock_response.choices = [Mock()]
    mock_response.choices[0].message.content = "This is a test response"
    mock_response.model = "gpt-3.5-turbo"
    mock_response.usage = Mock()
    mock_response.usage.prompt_tokens = 10
    mock_response.usage.completion_tokens = 20
    mock_response.usage.total_tokens = 30
    return mock_response

class TestBasicEndpoints:
    """Test basic endpoints"""
    
    def test_root_endpoint(self):
        """Test the root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "endpoints" in response.json()
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

class TestChatEndpoints:
    """Test chat-related endpoints"""
    
    @patch('tutorials.ai_integration.openai_integration.client')
    def test_chat_completion(self, mock_client, mock_openai_response):
        """Test basic chat completion"""
        mock_client.chat.completions.create.return_value = mock_openai_response
        
        chat_data = {
            "messages": [
                {"role": "user", "content": "Hello, AI!"}
            ],
            "model": "gpt-3.5-turbo",
            "temperature": 0.7
        }
        
        response = client.post("/chat", json=chat_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert "usage" in data
        assert data["model"] == "gpt-3.5-turbo"
    
    @patch('tutorials.ai_integration.openai_integration.client')
    def test_chat_with_system_message(self, mock_client, mock_openai_response):
        """Test chat with system message"""
        mock_client.chat.completions.create.return_value = mock_openai_response
        
        chat_data = {
            "messages": [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "What's the weather?"}
            ]
        }
        
        response = client.post("/chat", json=chat_data)
        assert response.status_code == 200
    
    @patch('tutorials.ai_integration.openai_integration.client')
    def test_conversation_context(self, mock_client, mock_openai_response):
        """Test conversation with context management"""
        mock_client.chat.completions.create.return_value = mock_openai_response
        
        conversation_id = "test-conv-123"
        
        # First message
        response1 = client.post(
            f"/chat/conversation/{conversation_id}",
            params={"message": "Hello"}
        )
        assert response1.status_code == 200
        assert response1.json()["conversation_id"] == conversation_id
        
        # Second message (should have context)
        response2 = client.post(
            f"/chat/conversation/{conversation_id}",
            params={"message": "How are you?"}
        )
        assert response2.status_code == 200
        assert response2.json()["message_count"] > 2  # System + 2 user + 2 assistant
    
    def test_delete_conversation(self):
        """Test deleting a conversation"""
        # Create a conversation
        conversations["test-conv"] = [{"role": "user", "content": "test"}]
        
        # Delete it
        response = client.delete("/chat/conversation/test-conv")
        assert response.status_code == 200
        assert "test-conv" not in conversations
    
    def test_delete_nonexistent_conversation(self):
        """Test deleting a conversation that doesn't exist"""
        response = client.delete("/chat/conversation/nonexistent")
        assert response.status_code == 404

class TestTextProcessing:
    """Test text processing endpoints"""
    
    @patch('tutorials.ai_integration.openai_integration.client')
    def test_summarization(self, mock_client):
        """Test text summarization"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "This is a summary."
        mock_client.chat.completions.create.return_value = mock_response
        
        summarization_data = {
            "text": "This is a very long text that needs to be summarized. " * 10,
            "max_length": 50
        }
        
        response = client.post("/summarize", json=summarization_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "summary" in data
        assert "original_length" in data
        assert "summary_length" in data
    
    @patch('tutorials.ai_integration.openai_integration.client')
    def test_sentiment_analysis(self, mock_client):
        """Test sentiment analysis"""
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = json.dumps({
            "sentiment": "positive",
            "confidence": 0.95,
            "explanation": "The text expresses happiness"
        })
        mock_client.chat.completions.create.return_value = mock_response
        
        sentiment_data = {
            "text": "I love this product! It's amazing!"
        }
        
        response = client.post("/analyze-sentiment", json=sentiment_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "analysis" in data
        assert "text" in data

class TestValidation:
    """Test request validation"""
    
    def test_empty_messages(self):
        """Test chat with empty messages"""
        chat_data = {
            "messages": []
        }
        
        response = client.post("/chat", json=chat_data)
        assert response.status_code == 422  # Validation error
    
    def test_invalid_temperature(self):
        """Test chat with invalid temperature"""
        chat_data = {
            "messages": [{"role": "user", "content": "test"}],
            "temperature": 3.0  # Max is 2.0
        }
        
        response = client.post("/chat", json=chat_data)
        assert response.status_code == 422
    
    def test_empty_summarization_text(self):
        """Test summarization with too short text"""
        summarization_data = {
            "text": "Short"  # Min length is 10
        }
        
        response = client.post("/summarize", json=summarization_data)
        assert response.status_code == 422

class TestErrorHandling:
    """Test error handling"""
    
    @patch('tutorials.ai_integration.openai_integration.client')
    def test_openai_api_error(self, mock_client):
        """Test handling of OpenAI API errors"""
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        
        chat_data = {
            "messages": [{"role": "user", "content": "test"}]
        }
        
        response = client.post("/chat", json=chat_data)
        assert response.status_code == 500
        assert "error" in response.json()["detail"].lower()

class TestImageGeneration:
    """Test image generation endpoints"""
    
    @patch('tutorials.ai_integration.openai_integration.client')
    def test_generate_image(self, mock_client):
        """Test image generation"""
        mock_response = Mock()
        mock_response.data = [Mock(url="https://example.com/image.png")]
        mock_client.images.generate.return_value = mock_response
        
        image_data = {
            "prompt": "A beautiful sunset",
            "n": 1,
            "size": "1024x1024"
        }
        
        response = client.post("/generate-image", json=image_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "images" in data
        assert len(data["images"]) == 1
        assert "url" in data["images"][0]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
