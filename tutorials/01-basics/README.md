# Tutorial 1: FastAPI Basics

## Introduction

FastAPI is a modern, fast (high-performance) web framework for building APIs with Python 3.8+ based on standard Python type hints.

## Why FastAPI?

- **Fast**: Very high performance, on par with NodeJS and Go
- **Fast to code**: Increase development speed by 200-300%
- **Fewer bugs**: Reduce human errors by about 40%
- **Intuitive**: Great editor support with auto-completion
- **Easy**: Designed to be easy to use and learn
- **Standards-based**: Based on OpenAPI and JSON Schema

## Your First FastAPI Application

### Step 1: Installation

```bash
pip install fastapi uvicorn[standard]
```

### Step 2: Create main.py

See `main.py` in this directory for the complete example.

### Step 3: Run the Application

```bash
uvicorn main:app --reload
```

### Step 4: Test Your API

- Open your browser to http://127.0.0.1:8000
- Interactive API docs: http://127.0.0.1:8000/docs
- Alternative docs: http://127.0.0.1:8000/redoc

## Key Concepts

### 1. Path Parameters

```python
@app.get("/items/{item_id}")
async def read_item(item_id: int):
    return {"item_id": item_id}
```

### 2. Query Parameters

```python
@app.get("/items/")
async def read_items(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}
```

### 3. Request Body with Pydantic

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    price: float
    is_offer: bool = False

@app.post("/items/")
async def create_item(item: Item):
    return item
```

### 4. Response Models

```python
@app.post("/items/", response_model=Item)
async def create_item(item: Item):
    return item
```

## Exercises

1. Create a GET endpoint that returns your name and age
2. Create a POST endpoint that accepts a user profile
3. Add query parameters for filtering
4. Implement proper error handling with HTTPException

## Next Steps

Move on to Tutorial 2 to learn about AI integration with FastAPI!
