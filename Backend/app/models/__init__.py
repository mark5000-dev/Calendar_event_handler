"""
SQLAlchemy ORM models for database tables.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.constants import EventType, EventStatus, ReminderStatus, TodoStatus, TodoPriority


class User(Base):
    """User account model."""
    __tablename__ = "users"

    id = String(36, primary_key=True)  # UUID
    email = String(255, unique=True, nullable=False, index=True)
    username = String(255, unique=True, nullable=False)
    hashed_password = String(255, nullable=False)
    
    is_active = Boolean(default=True)
    created_at = DateTime(timezone=True, default=datetime.utcnow)
    updated_at = DateTime(timezone=True, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    events = relationship("Event", back_populates="user", cascade="all, delete-orphan")
    todos = relationship("TodoItem", back_populates="user", cascade="all, delete-orphan")
    meal_plans = relationship("MealPlan", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")


class Event(Base):
    """Event model for calendar events."""
    __tablename__ = "events"

    id = String(36, primary_key=True)  # UUID
    user_id = String(36, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    title = String(255, nullable=False)
    description = Text(nullable=True)
    event_type = Enum(EventType, default=EventType.CUSTOM)
    
    start_time = DateTime(timezone=True, nullable=False, index=True)
    end_time = DateTime(timezone=True, nullable=False)
    
    # Recurrence rule (RFC 5545 RRULE format)
    # Example: "FREQ=YEARLY;BYMONTH=5;BYDAY=1SA" (1st Saturday of May)
    rrule = String(500, nullable=True)
    
    status = Enum(EventStatus, default=EventStatus.SCHEDULED)
    is_favorite = Boolean(default=False)  # For auto-reminders on favorites
    
    # External integrations (for later)
    external_source = String(50, nullable=True)  # e.g., "google_calendar"
    external_id = String(255, nullable=True)
    
    created_at = DateTime(timezone=True, default=datetime.utcnow)
    updated_at = DateTime(timezone=True, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="events")
    reminders = relationship("Reminder", back_populates="event", cascade="all, delete-orphan")


class Reminder(Base):
    """Reminder model for event reminders."""
    __tablename__ = "reminders"

    id = String(36, primary_key=True)  # UUID
    event_id = String(36, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # How many minutes before the event should this reminder trigger
    minutes_before = Integer(nullable=False)
    
    status = Enum(ReminderStatus, default=ReminderStatus.PENDING)
    reminder_type = String(50, default="email")  # Future: SMS, PUSH, etc.
    
    # When the reminder was actually sent
    sent_at = DateTime(timezone=True, nullable=True)
    error_message = Text(nullable=True)
    
    created_at = DateTime(timezone=True, default=datetime.utcnow)
    updated_at = DateTime(timezone=True, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    event = relationship("Event", back_populates="reminders")


class TodoItem(Base):
    """To-do list item model."""
    __tablename__ = "todo_items"

    id = String(36, primary_key=True)  # UUID
    user_id = String(36, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    title = String(255, nullable=False)
    description = Text(nullable=True)
    priority = Enum(TodoPriority, default=TodoPriority.MEDIUM)
    status = Enum(TodoStatus, default=TodoStatus.PENDING)
    
    due_date = DateTime(timezone=True, nullable=True, index=True)
    completed_at = DateTime(timezone=True, nullable=True)
    
    created_at = DateTime(timezone=True, default=datetime.utcnow)
    updated_at = DateTime(timezone=True, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="todos")


class MealPlan(Base):
    """Meal plan model for meal planning."""
    __tablename__ = "meal_plans"

    id = String(36, primary_key=True)  # UUID
    user_id = String(36, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    meal_date = DateTime(timezone=True, nullable=False, index=True)
    meal_type = String(50, nullable=False)  # breakfast, lunch, dinner
    
    meal_name = String(255, nullable=False)
    description = Text(nullable=True)
    ingredients = Text(nullable=True)  # JSON or comma-separated
    notes = Text(nullable=True)
    
    created_at = DateTime(timezone=True, default=datetime.utcnow)
    updated_at = DateTime(timezone=True, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="meal_plans")


class Favorite(Base):
    """Favorite artists/performers for auto-reminders."""
    __tablename__ = "favorites"

    id = String(36, primary_key=True)  # UUID
    user_id = String(36, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # Type: artist, band, comedian, sports_team, etc.
    favorite_type = String(50, nullable=False)
    name = String(255, nullable=False)
    
    # External IDs for future integration
    external_id = String(255, nullable=True)
    external_source = String(50, nullable=True)  # e.g., "spotify", "ticketmaster"
    
    # If true, automatically create events when this artist performs
    auto_add_events = Boolean(default=True)
    
    created_at = DateTime(timezone=True, default=datetime.utcnow)
    updated_at = DateTime(timezone=True, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="favorites")
