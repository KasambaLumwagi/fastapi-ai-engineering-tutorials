# Tutorial 3: Database Integration with SQLAlchemy

## Introduction

Learn how to integrate databases into your FastAPI applications using SQLAlchemy ORM.

## Topics Covered

- SQLAlchemy setup and configuration
- Database models and relationships
- CRUD operations with async support
- Database migrations with Alembic
- Connection pooling and optimization

## Setup

```bash
pip install sqlalchemy alembic asyncpg psycopg2-binary
```

## Database Models

See `models.py` for example database models including:
- User model
- Post model with relationships
- Comment model with foreign keys

## Running the Tutorial

```bash
# Initialize database
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head

# Run the application
uvicorn database_tutorial:app --reload --port 8003
```

## Key Concepts

### 1. Async Database Operations
Using SQLAlchemy 2.0 with async support for better performance.

### 2. Relationships
One-to-many and many-to-many relationships between models.

### 3. Migrations
Managing database schema changes with Alembic.

### 4. Query Optimization
Using eager loading and query optimization techniques.

## Exercises

1. Create a new model for a blog application
2. Implement pagination for database queries
3. Add full-text search functionality
4. Implement soft deletes
5. Create database indexes for performance
