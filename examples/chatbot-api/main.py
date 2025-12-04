"""
Example: AI-Powered Chatbot API
================================

A complete example of a chatbot API using FastAPI and OpenAI.

Features:
- Multi-turn conversations with context
- Conversation history storage
- Rate limiting
- Streaming responses
- User authentication
"""

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
import openai
from openai import OpenAI
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import json
import asyncio
from collections import defaultdict

load_dotenv()

app = FastAPI(
    title="AI Chatbot API",
    description="Production-ready chatbot API with OpenAI integration",
    version="1.0.0"
)

# Initialize OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Models
class Message(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[str] = None
    stream: bool = False
    model: str = "gpt-3.5-turbo"
    temperature: float = Field(default=0.7, ge=0, le=2)

class ChatResponse(BaseModel):
    conversation_id: str
    message: str
    timestamp: datetime
    tokens_used: int

class Conversation(BaseModel):
    id: str
    messages: List[Message]
    created_at: datetime
    updated_at: datetime
    total_tokens: int = 0

# In-memory storage (use database in production)
conversations: Dict[str, Conversation] = {}
user_requests: Dict[str, List[datetime]] = defaultdict(list)

# Rate limiting configuration
RATE_LIMIT_REQUESTS = 10
RATE_LIMIT_WINDOW = 60  # seconds

# Simple API key authentication
def verify_api_key(x_api_key: str = Header(...)):
    """Verify API key from header"""
    valid_keys = os.getenv("API_KEYS", "demo-key-123").split(",")
    if x_api_key not in valid_keys:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key

def check_rate_limit(api_key: str):
    """Check if user has exceeded rate limit"""
    now = datetime.now()
    # Remove old requests
    user_requests[api_key] = [
        req_time for req_time in user_requests[api_key]
        if now - req_time < timedelta(seconds=RATE_LIMIT_WINDOW)
    ]
    
    # Check limit
    if len(user_requests[api_key]) >= RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail=f"Rate limit exceeded. Max {RATE_LIMIT_REQUESTS} requests per {RATE_LIMIT_WINDOW} seconds"
        )
    
    # Add current request
    user_requests[api_key].append(now)

@app.get("/", tags=["Root"])
async def root():
    """API information"""
    return {
        "name": "AI Chatbot API",
        "version": "1.0.0",
        "endpoints": {
            "chat": "/chat",
            "conversations": "/conversations",
            "conversation_detail": "/conversations/{conversation_id}"
        }
    }

@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(
    request: ChatRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Send a message to the chatbot
    
    Requires API key in X-API-Key header
    """
    # Check rate limit
    check_rate_limit(api_key)
    
    try:
        # Get or create conversation
        conversation_id = request.conversation_id or f"conv_{datetime.now().timestamp()}"
        
        if conversation_id not in conversations:
            conversations[conversation_id] = Conversation(
                id=conversation_id,
                messages=[
                    Message(
                        role="system",
                        content="You are a helpful, friendly AI assistant. Be concise but informative."
                    )
                ],
                created_at=datetime.now(),
                updated_at=datetime.now()
            )
        
        conversation = conversations[conversation_id]
        
        # Add user message
        user_message = Message(role="user", content=request.message)
        conversation.messages.append(user_message)
        
        # Prepare messages for OpenAI
        messages = [{"role": msg.role, "content": msg.content} for msg in conversation.messages]
        
        # Get response from OpenAI
        response = client.chat.completions.create(
            model=request.model,
            messages=messages,
            temperature=request.temperature,
            max_tokens=500
        )
        
        assistant_message = response.choices[0].message.content
        tokens_used = response.usage.total_tokens
        
        # Add assistant message to conversation
        conversation.messages.append(
            Message(role="assistant", content=assistant_message)
        )
        conversation.updated_at = datetime.now()
        conversation.total_tokens += tokens_used
        
        return ChatResponse(
            conversation_id=conversation_id,
            message=assistant_message,
            timestamp=datetime.now(),
            tokens_used=tokens_used
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/chat/stream", tags=["Chat"])
async def chat_stream(
    request: ChatRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Stream chatbot responses in real-time
    """
    check_rate_limit(api_key)
    
    async def generate():
        try:
            conversation_id = request.conversation_id or f"conv_{datetime.now().timestamp()}"
            
            if conversation_id not in conversations:
                conversations[conversation_id] = Conversation(
                    id=conversation_id,
                    messages=[
                        Message(
                            role="system",
                            content="You are a helpful AI assistant."
                        )
                    ],
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
            
            conversation = conversations[conversation_id]
            conversation.messages.append(Message(role="user", content=request.message))
            
            messages = [{"role": msg.role, "content": msg.content} for msg in conversation.messages]
            
            # Stream response
            stream = client.chat.completions.create(
                model=request.model,
                messages=messages,
                temperature=request.temperature,
                stream=True
            )
            
            full_response = ""
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield f"data: {json.dumps({'content': content, 'conversation_id': conversation_id})}\n\n"
            
            # Save complete response
            conversation.messages.append(Message(role="assistant", content=full_response))
            conversation.updated_at = datetime.now()
            
            yield f"data: {json.dumps({'done': True, 'conversation_id': conversation_id})}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")

@app.get("/conversations", tags=["Conversations"])
async def list_conversations(
    api_key: str = Depends(verify_api_key),
    limit: int = 10,
    offset: int = 0
):
    """
    List all conversations
    """
    conv_list = list(conversations.values())
    total = len(conv_list)
    
    # Sort by updated_at descending
    conv_list.sort(key=lambda x: x.updated_at, reverse=True)
    
    # Paginate
    paginated = conv_list[offset:offset + limit]
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "conversations": [
            {
                "id": conv.id,
                "message_count": len(conv.messages) - 1,  # Exclude system message
                "created_at": conv.created_at,
                "updated_at": conv.updated_at,
                "total_tokens": conv.total_tokens
            }
            for conv in paginated
        ]
    }

@app.get("/conversations/{conversation_id}", tags=["Conversations"])
async def get_conversation(
    conversation_id: str,
    api_key: str = Depends(verify_api_key)
):
    """
    Get a specific conversation with all messages
    """
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    conversation = conversations[conversation_id]
    
    return {
        "id": conversation.id,
        "messages": [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp
            }
            for msg in conversation.messages
            if msg.role != "system"  # Don't expose system messages
        ],
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at,
        "total_tokens": conversation.total_tokens
    }

@app.delete("/conversations/{conversation_id}", tags=["Conversations"])
async def delete_conversation(
    conversation_id: str,
    api_key: str = Depends(verify_api_key)
):
    """
    Delete a conversation
    """
    if conversation_id not in conversations:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    del conversations[conversation_id]
    
    return {"message": "Conversation deleted successfully"}

@app.get("/stats", tags=["System"])
async def get_stats(api_key: str = Depends(verify_api_key)):
    """
    Get API usage statistics
    """
    total_conversations = len(conversations)
    total_messages = sum(len(conv.messages) - 1 for conv in conversations.values())
    total_tokens = sum(conv.total_tokens for conv in conversations.values())
    
    return {
        "total_conversations": total_conversations,
        "total_messages": total_messages,
        "total_tokens": total_tokens,
        "active_users": len(user_requests)
    }

@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
