"""
Tutorial 2: OpenAI Integration with FastAPI
===========================================

This module demonstrates how to integrate OpenAI's API with FastAPI:
- Chat completions
- Streaming responses
- Function calling
- Image generation
- Error handling and retries
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import openai
from openai import OpenAI
import os
from dotenv import load_dotenv
import asyncio
import json
from datetime import datetime

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="OpenAI Integration Tutorial",
    description="Learn how to integrate OpenAI with FastAPI",
    version="1.0.0"
)

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Pydantic Models
class ChatMessage(BaseModel):
    """Single chat message"""
    role: str = Field(..., description="Role: system, user, or assistant")
    content: str = Field(..., description="Message content")

class ChatRequest(BaseModel):
    """Chat completion request"""
    messages: List[ChatMessage]
    model: str = Field(default="gpt-3.5-turbo", description="OpenAI model to use")
    temperature: float = Field(default=0.7, ge=0, le=2, description="Sampling temperature")
    max_tokens: Optional[int] = Field(None, ge=1, le=4000, description="Maximum tokens to generate")
    stream: bool = Field(default=False, description="Enable streaming responses")

class ChatResponse(BaseModel):
    """Chat completion response"""
    response: str
    model: str
    usage: Dict[str, int]
    created_at: datetime

class ImageGenerationRequest(BaseModel):
    """Image generation request"""
    prompt: str = Field(..., min_length=1, max_length=1000)
    n: int = Field(default=1, ge=1, le=4, description="Number of images to generate")
    size: str = Field(default="1024x1024", description="Image size")

class SummarizationRequest(BaseModel):
    """Text summarization request"""
    text: str = Field(..., min_length=10, description="Text to summarize")
    max_length: int = Field(default=150, ge=50, le=500, description="Maximum summary length")

class SentimentRequest(BaseModel):
    """Sentiment analysis request"""
    text: str = Field(..., min_length=1, description="Text to analyze")

# In-memory conversation history
conversations: Dict[str, List[Dict]] = {}

@app.get("/", tags=["Root"])
async def root():
    """Welcome endpoint"""
    return {
        "message": "OpenAI Integration Tutorial",
        "endpoints": {
            "chat": "/chat",
            "stream": "/chat/stream",
            "image": "/generate-image",
            "summarize": "/summarize",
            "sentiment": "/analyze-sentiment"
        }
    }

@app.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat_completion(request: ChatRequest):
    """
    Create a chat completion using OpenAI
    
    - **messages**: List of chat messages
    - **model**: OpenAI model (default: gpt-3.5-turbo)
    - **temperature**: Sampling temperature (0-2)
    - **max_tokens**: Maximum tokens to generate
    """
    try:
        # Convert Pydantic models to dicts
        messages = [msg.dict() for msg in request.messages]
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model=request.model,
            messages=messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens
        )
        
        # Extract response
        assistant_message = response.choices[0].message.content
        
        return ChatResponse(
            response=assistant_message,
            model=response.model,
            usage={
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            },
            created_at=datetime.now()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OpenAI API error: {str(e)}")

@app.post("/chat/stream", tags=["Chat"])
async def chat_completion_stream(request: ChatRequest):
    """
    Create a streaming chat completion
    
    Returns a stream of Server-Sent Events (SSE)
    """
    async def generate():
        try:
            messages = [msg.dict() for msg in request.messages]
            
            # Create streaming response
            stream = client.chat.completions.create(
                model=request.model,
                messages=messages,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    yield f"data: {json.dumps({'content': content})}\n\n"
            
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")

@app.post("/chat/conversation/{conversation_id}", tags=["Chat"])
async def continue_conversation(conversation_id: str, message: str):
    """
    Continue a conversation with context
    
    - **conversation_id**: Unique conversation identifier
    - **message**: User message
    """
    try:
        # Initialize conversation if it doesn't exist
        if conversation_id not in conversations:
            conversations[conversation_id] = [
                {"role": "system", "content": "You are a helpful AI assistant."}
            ]
        
        # Add user message
        conversations[conversation_id].append({"role": "user", "content": message})
        
        # Get response from OpenAI
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=conversations[conversation_id]
        )
        
        assistant_message = response.choices[0].message.content
        
        # Add assistant response to conversation
        conversations[conversation_id].append({"role": "assistant", "content": assistant_message})
        
        return {
            "conversation_id": conversation_id,
            "response": assistant_message,
            "message_count": len(conversations[conversation_id])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.post("/generate-image", tags=["Image Generation"])
async def generate_image(request: ImageGenerationRequest):
    """
    Generate images using DALL-E
    
    - **prompt**: Image description
    - **n**: Number of images (1-4)
    - **size**: Image size (256x256, 512x512, 1024x1024)
    """
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=request.prompt,
            n=request.n,
            size=request.size
        )
        
        images = [{"url": img.url} for img in response.data]
        
        return {
            "prompt": request.prompt,
            "images": images,
            "created_at": datetime.now()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image generation error: {str(e)}")

@app.post("/summarize", tags=["Text Processing"])
async def summarize_text(request: SummarizationRequest):
    """
    Summarize text using GPT
    
    - **text**: Text to summarize
    - **max_length**: Maximum summary length in words
    """
    try:
        prompt = f"Summarize the following text in approximately {request.max_length} words:\n\n{request.text}"
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that creates concise summaries."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5
        )
        
        summary = response.choices[0].message.content
        
        return {
            "original_length": len(request.text.split()),
            "summary": summary,
            "summary_length": len(summary.split())
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summarization error: {str(e)}")

@app.post("/analyze-sentiment", tags=["Text Processing"])
async def analyze_sentiment(request: SentimentRequest):
    """
    Analyze sentiment of text using GPT
    
    - **text**: Text to analyze
    """
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a sentiment analysis expert. Analyze the sentiment and respond with JSON containing 'sentiment' (positive/negative/neutral), 'confidence' (0-1), and 'explanation'."},
                {"role": "user", "content": request.text}
            ],
            temperature=0.3
        )
        
        result = response.choices[0].message.content
        
        # Try to parse as JSON
        try:
            sentiment_data = json.loads(result)
        except:
            sentiment_data = {"raw_response": result}
        
        return {
            "text": request.text,
            "analysis": sentiment_data,
            "analyzed_at": datetime.now()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sentiment analysis error: {str(e)}")

@app.delete("/chat/conversation/{conversation_id}", tags=["Chat"])
async def delete_conversation(conversation_id: str):
    """
    Delete a conversation history
    
    - **conversation_id**: Conversation to delete
    """
    if conversation_id in conversations:
        del conversations[conversation_id]
        return {"message": "Conversation deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Conversation not found")

@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "active_conversations": len(conversations),
        "timestamp": datetime.now()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
