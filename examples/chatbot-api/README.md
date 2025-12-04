# AI-Powered Chatbot API Example

A production-ready chatbot API built with FastAPI and OpenAI.

## Features

- ✅ Multi-turn conversations with context management
- ✅ Streaming responses for real-time interaction
- ✅ API key authentication
- ✅ Rate limiting (10 requests per minute)
- ✅ Conversation history
- ✅ Usage statistics
- ✅ Comprehensive error handling

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```env
OPENAI_API_KEY=your_openai_api_key
API_KEYS=demo-key-123,another-key-456
```

3. Run the application:
```bash
uvicorn main:app --reload
```

## API Endpoints

### Chat
- `POST /chat` - Send a message to the chatbot
- `POST /chat/stream` - Stream chatbot responses

### Conversations
- `GET /conversations` - List all conversations
- `GET /conversations/{id}` - Get conversation details
- `DELETE /conversations/{id}` - Delete a conversation

### System
- `GET /stats` - Get usage statistics
- `GET /health` - Health check

## Usage Examples

### Basic Chat
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "X-API-Key: demo-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, how are you?",
    "model": "gpt-3.5-turbo"
  }'
```

### Continue Conversation
```bash
curl -X POST "http://localhost:8000/chat" \
  -H "X-API-Key: demo-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Tell me more",
    "conversation_id": "conv_1234567890"
  }'
```

### Stream Response
```bash
curl -X POST "http://localhost:8000/chat/stream" \
  -H "X-API-Key: demo-key-123" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Write a short story",
    "stream": true
  }'
```

## Authentication

All endpoints (except `/health`) require an API key in the `X-API-Key` header.

## Rate Limiting

- 10 requests per 60 seconds per API key
- Returns 429 status code when exceeded

## Production Deployment

### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t chatbot-api .
docker run -p 8000:8000 --env-file .env chatbot-api
```

## Testing

Run tests:
```bash
pytest tests/ -v
```

## License

MIT
