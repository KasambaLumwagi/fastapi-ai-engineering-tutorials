# Tutorial 2: AI Integration with FastAPI

## Introduction

Learn how to integrate AI models and services into your FastAPI applications. This tutorial covers:
- OpenAI API integration
- Hugging Face models
- Streaming responses
- Rate limiting
- Error handling for AI services

## Prerequisites

- Completed Tutorial 1 (Basics)
- OpenAI API key (get one at https://platform.openai.com/)
- Basic understanding of AI/ML concepts

## Setup

1. Install required packages:
```bash
pip install openai anthropic transformers
```

2. Create a `.env` file:
```
OPENAI_API_KEY=your_api_key_here
ANTHROPIC_API_KEY=your_api_key_here
```

## Topics Covered

### 1. OpenAI Integration
- Chat completions
- Streaming responses
- Function calling
- Image generation with DALL-E

### 2. Hugging Face Models
- Loading pre-trained models
- Text generation
- Sentiment analysis
- Named Entity Recognition (NER)

### 3. Custom ML Models
- Loading custom models
- Preprocessing and postprocessing
- Batch predictions

### 4. Best Practices
- Async operations for AI calls
- Caching responses
- Rate limiting
- Error handling and retries
- Cost optimization

## Examples

See the code files in this directory:
- `openai_integration.py` - OpenAI API examples
- `huggingface_integration.py` - Hugging Face examples
- `streaming_responses.py` - Streaming AI responses
- `rate_limiting.py` - Rate limiting implementation

## Running the Examples

```bash
# OpenAI integration
uvicorn openai_integration:app --reload --port 8001

# Hugging Face integration
uvicorn huggingface_integration:app --reload --port 8002

# Streaming responses
uvicorn streaming_responses:app --reload --port 8003
```

## Exercises

1. Create a chatbot endpoint using OpenAI
2. Implement sentiment analysis using Hugging Face
3. Add rate limiting to prevent API abuse
4. Create a streaming endpoint for long-form content generation
5. Implement caching to reduce API costs

## Next Steps

Move on to Tutorial 3 to learn about database integration!
