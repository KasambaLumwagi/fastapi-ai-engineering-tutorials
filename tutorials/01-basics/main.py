"""
Tutorial 1: FastAPI Basics - Your First API
============================================

This module demonstrates the fundamental concepts of FastAPI including:
- Creating a basic FastAPI application
- Path parameters and query parameters
- Request and response models with Pydantic
- Automatic API documentation
- Error handling
"""

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="FastAPI Basics Tutorial",
    description="Learn the fundamentals of FastAPI",
    version="1.0.0"
)

# Pydantic Models
class Item(BaseModel):
    """Model for an item in our inventory"""
    name: str = Field(..., min_length=1, max_length=100, description="Item name")
    description: Optional[str] = Field(None, max_length=500)
    price: float = Field(..., gt=0, description="Price must be greater than 0")
    tax: Optional[float] = Field(None, ge=0, le=100)
    tags: List[str] = Field(default_factory=list)

class ItemResponse(BaseModel):
    """Response model for item operations"""
    id: int
    name: str
    price: float
    created_at: datetime

class User(BaseModel):
    """User profile model"""
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    full_name: Optional[str] = None
    age: Optional[int] = Field(None, ge=0, le=150)

# In-memory database (for demonstration)
items_db = {}
item_counter = 0

# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """
    Welcome endpoint
    Returns a welcome message
    """
    return {
        "message": "Welcome to FastAPI Basics Tutorial!",
        "docs": "/docs",
        "tutorial": "01-basics"
    }

# Simple GET endpoint
@app.get("/hello/{name}", tags=["Basics"])
async def say_hello(name: str):
    """
    Say hello to a person
    
    - **name**: The person's name
    """
    return {"message": f"Hello, {name}!"}

# Path parameters with type validation
@app.get("/items/{item_id}", response_model=ItemResponse, tags=["Items"])
async def read_item(item_id: int):
    """
    Get an item by ID
    
    - **item_id**: The ID of the item to retrieve
    """
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    return items_db[item_id]

# Query parameters
@app.get("/search/", tags=["Search"])
async def search_items(
    q: Optional[str] = Query(None, min_length=3, max_length=50, description="Search query"),
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Number of items to return")
):
    """
    Search items with pagination
    
    - **q**: Search query (optional)
    - **skip**: Number of items to skip (default: 0)
    - **limit**: Maximum number of items to return (default: 10)
    """
    # Filter items based on query
    filtered_items = list(items_db.values())
    
    if q:
        filtered_items = [
            item for item in filtered_items 
            if q.lower() in item["name"].lower()
        ]
    
    # Apply pagination
    paginated_items = filtered_items[skip:skip + limit]
    
    return {
        "query": q,
        "skip": skip,
        "limit": limit,
        "total": len(filtered_items),
        "items": paginated_items
    }

# POST endpoint with request body
@app.post("/items/", response_model=ItemResponse, status_code=201, tags=["Items"])
async def create_item(item: Item):
    """
    Create a new item
    
    - **name**: Item name (required)
    - **description**: Item description (optional)
    - **price**: Item price (required, must be > 0)
    - **tax**: Tax percentage (optional, 0-100)
    - **tags**: List of tags (optional)
    """
    global item_counter
    item_counter += 1
    
    item_data = {
        "id": item_counter,
        "name": item.name,
        "description": item.description,
        "price": item.price,
        "tax": item.tax,
        "tags": item.tags,
        "created_at": datetime.now()
    }
    
    items_db[item_counter] = item_data
    return item_data

# PUT endpoint for updates
@app.put("/items/{item_id}", response_model=ItemResponse, tags=["Items"])
async def update_item(item_id: int, item: Item):
    """
    Update an existing item
    
    - **item_id**: The ID of the item to update
    - **item**: Updated item data
    """
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    
    items_db[item_id].update({
        "name": item.name,
        "description": item.description,
        "price": item.price,
        "tax": item.tax,
        "tags": item.tags
    })
    
    return items_db[item_id]

# DELETE endpoint
@app.delete("/items/{item_id}", tags=["Items"])
async def delete_item(item_id: int):
    """
    Delete an item
    
    - **item_id**: The ID of the item to delete
    """
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item not found")
    
    deleted_item = items_db.pop(item_id)
    return {"message": "Item deleted successfully", "item": deleted_item}

# User profile endpoint
@app.post("/users/", tags=["Users"])
async def create_user(user: User):
    """
    Create a user profile
    
    - **username**: Username (3-50 characters)
    - **email**: Email address
    - **full_name**: Full name (optional)
    - **age**: Age (optional, 0-150)
    """
    return {
        "message": "User created successfully",
        "user": user.dict(),
        "created_at": datetime.now()
    }

# Health check endpoint
@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint
    Returns the status of the API
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "total_items": len(items_db)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
