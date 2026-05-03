"""
Event management routes.
"""
from uuid import uuid4
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models import User, Event, Reminder
from app.schemas import EventCreate, EventResponse, EventUpdate, ReminderCreate
from app.api.dependencies import get_current_user
from app.core.constants import ReminderStatus

router = APIRouter()


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_data: EventCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Event:
    """
    Create a new event.
    
    Args:
        event_data: Event creation data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created event
    """
    # Create event
    new_event = Event(
        id=str(uuid4()),
        user_id=current_user.id,
        title=event_data.title,
        description=event_data.description,
        event_type=event_data.event_type,
        start_time=event_data.start_time,
        end_time=event_data.end_time,
        rrule=event_data.rrule,
        is_favorite=event_data.is_favorite,
    )
    
    db.add(new_event)
    await db.flush()
    
    # Create reminders if provided, otherwise use defaults
    if event_data.reminders:
        for reminder_data in event_data.reminders:
            reminder = Reminder(
                id=str(uuid4()),
                event_id=new_event.id,
                minutes_before=reminder_data.minutes_before,
                reminder_type=reminder_data.reminder_type,
                status=ReminderStatus.PENDING,
            )
            db.add(reminder)
    else:
        # Add default reminders based on event type
        from app.core.constants import DEFAULT_REMINDERS
        
        default_mins = DEFAULT_REMINDERS.get(event_data.event_type, [1440])
        for minutes in default_mins:
            reminder = Reminder(
                id=str(uuid4()),
                event_id=new_event.id,
                minutes_before=minutes,
                reminder_type="email",
                status=ReminderStatus.PENDING,
            )
            db.add(reminder)
    
    await db.commit()
    await db.refresh(new_event)
    
    return new_event


@router.get("", response_model=list[EventResponse])
async def list_events(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[Event]:
    """
    List all events for current user.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of events
    """
    user = await db.get(User, current_user.id)
    return user.events if user else []


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Event:
    """
    Get a specific event.
    
    Args:
        event_id: Event ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Event details
        
    Raises:
        HTTPException: If event not found or not authorized
    """
    event = await db.get(Event, event_id)
    
    if not event or event.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )
    
    return event


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    event_data: EventUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Event:
    """
    Update an event.
    
    Args:
        event_id: Event ID
        event_data: Updated event data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated event
        
    Raises:
        HTTPException: If event not found or not authorized
    """
    event = await db.get(Event, event_id)
    
    if not event or event.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )
    
    # Update only provided fields
    update_data = event_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(event, field, value)
    
    event.updated_at = datetime.now(timezone.utc)
    
    await db.commit()
    await db.refresh(event)
    
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete an event.
    
    Args:
        event_id: Event ID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If event not found or not authorized
    """
    event = await db.get(Event, event_id)
    
    if not event or event.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )
    
    await db.delete(event)
    await db.commit()
