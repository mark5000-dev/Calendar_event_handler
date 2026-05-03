"""
Pydantic schemas for API request/response validation.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.core.constants import (
    EventType,
    EventStatus,
    ReminderStatus,
    TodoStatus,
    TodoPriority,
)


# ============================================================================
# User Schemas
# ============================================================================

class UserCreate(BaseModel):
    """User registration schema."""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=8, max_length=255)


class UserLogin(BaseModel):
    """User login schema."""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response schema."""
    id: str
    email: str
    username: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"


# ============================================================================
# Event Schemas
# ============================================================================

class ReminderCreate(BaseModel):
    """Create reminder schema."""
    minutes_before: int = Field(..., gt=0)
    reminder_type: str = "email"


class ReminderResponse(BaseModel):
    """Reminder response schema."""
    id: str
    event_id: str
    minutes_before: int
    status: ReminderStatus
    reminder_type: str
    sent_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EventCreate(BaseModel):
    """Create event schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    event_type: EventType = EventType.CUSTOM
    start_time: datetime
    end_time: datetime
    rrule: Optional[str] = None
    is_favorite: bool = False
    reminders: Optional[list[ReminderCreate]] = None


class EventUpdate(BaseModel):
    """Update event schema."""
    title: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[EventType] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    rrule: Optional[str] = None
    is_favorite: Optional[bool] = None
    status: Optional[EventStatus] = None


class EventResponse(BaseModel):
    """Event response schema."""
    id: str
    user_id: str
    title: str
    description: Optional[str]
    event_type: EventType
    start_time: datetime
    end_time: datetime
    rrule: Optional[str]
    status: EventStatus
    is_favorite: bool
    reminders: list[ReminderResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Todo Schemas
# ============================================================================

class TodoItemCreate(BaseModel):
    """Create todo item schema."""
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    priority: TodoPriority = TodoPriority.MEDIUM
    due_date: Optional[datetime] = None


class TodoItemUpdate(BaseModel):
    """Update todo item schema."""
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[TodoPriority] = None
    status: Optional[TodoStatus] = None
    due_date: Optional[datetime] = None


class TodoItemResponse(BaseModel):
    """Todo item response schema."""
    id: str
    user_id: str
    title: str
    description: Optional[str]
    priority: TodoPriority
    status: TodoStatus
    due_date: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Meal Plan Schemas
# ============================================================================

class MealPlanCreate(BaseModel):
    """Create meal plan schema."""
    meal_date: datetime
    meal_type: str = Field(..., min_length=1, max_length=50)  # breakfast, lunch, dinner
    meal_name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    ingredients: Optional[str] = None
    notes: Optional[str] = None


class MealPlanUpdate(BaseModel):
    """Update meal plan schema."""
    meal_date: Optional[datetime] = None
    meal_type: Optional[str] = None
    meal_name: Optional[str] = None
    description: Optional[str] = None
    ingredients: Optional[str] = None
    notes: Optional[str] = None


class MealPlanResponse(BaseModel):
    """Meal plan response schema."""
    id: str
    user_id: str
    meal_date: datetime
    meal_type: str
    meal_name: str
    description: Optional[str]
    ingredients: Optional[str]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Favorite Schemas
# ============================================================================

class FavoriteCreate(BaseModel):
    """Create favorite schema."""
    favorite_type: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=255)
    auto_add_events: bool = True


class FavoriteResponse(BaseModel):
    """Favorite response schema."""
    id: str
    user_id: str
    favorite_type: str
    name: str
    auto_add_events: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================================
# Error Response
# ============================================================================

class ErrorResponse(BaseModel):
    """Standard error response schema."""
    detail: str
    error_code: Optional[str] = None
