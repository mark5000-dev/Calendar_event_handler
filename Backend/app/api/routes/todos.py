"""
To-do list management routes.
"""
from uuid import uuid4
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User, TodoItem
from app.schemas import TodoItemCreate, TodoItemResponse, TodoItemUpdate
from app.api.dependencies import get_current_user

router = APIRouter()


@router.post("", response_model=TodoItemResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo_data: TodoItemCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoItem:
    """
    Create a new to-do item.
    
    Args:
        todo_data: To-do item creation data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created to-do item
    """
    new_todo = TodoItem(
        id=str(uuid4()),
        user_id=current_user.id,
        title=todo_data.title,
        description=todo_data.description,
        priority=todo_data.priority,
        due_date=todo_data.due_date,
    )
    
    db.add(new_todo)
    await db.commit()
    await db.refresh(new_todo)
    
    return new_todo


@router.get("", response_model=list[TodoItemResponse])
async def list_todos(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[TodoItem]:
    """
    List all to-do items for current user.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of to-do items
    """
    user = await db.get(User, current_user.id)
    return user.todos if user else []


@router.get("/{todo_id}", response_model=TodoItemResponse)
async def get_todo(
    todo_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoItem:
    """
    Get a specific to-do item.
    
    Args:
        todo_id: To-do item ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        To-do item details
        
    Raises:
        HTTPException: If to-do item not found or not authorized
    """
    todo = await db.get(TodoItem, todo_id)
    
    if not todo or todo.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="To-do item not found",
        )
    
    return todo


@router.put("/{todo_id}", response_model=TodoItemResponse)
async def update_todo(
    todo_id: str,
    todo_data: TodoItemUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TodoItem:
    """
    Update a to-do item.
    
    Args:
        todo_id: To-do item ID
        todo_data: Updated to-do item data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated to-do item
        
    Raises:
        HTTPException: If to-do item not found or not authorized
    """
    todo = await db.get(TodoItem, todo_id)
    
    if not todo or todo.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="To-do item not found",
        )
    
    # Update only provided fields
    update_data = todo_data.dict(exclude_unset=True)
    
    # If marking as completed, set completed_at
    if "status" in update_data and update_data["status"].value == "completed":
        update_data["completed_at"] = datetime.now(timezone.utc)
    
    for field, value in update_data.items():
        setattr(todo, field, value)
    
    todo.updated_at = datetime.now(timezone.utc)
    
    await db.commit()
    await db.refresh(todo)
    
    return todo


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a to-do item.
    
    Args:
        todo_id: To-do item ID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If to-do item not found or not authorized
    """
    todo = await db.get(TodoItem, todo_id)
    
    if not todo or todo.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="To-do item not found",
        )
    
    await db.delete(todo)
    await db.commit()
