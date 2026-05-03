"""
Application-wide constants and enumerations.
"""
from enum import Enum


class EventType(str, Enum):
    """Types of events in the system."""
    SPORTS = "sports"           # F1, Daytona, Le Mans, Derby, etc.
    TV_SHOW = "tv_show"         # TV series episodes
    MOVIE = "movie"             # Movie releases/premieres
    CONCERT = "concert"         # Music performances
    COMEDY = "comedy"           # Comedy shows
    CUSTOM = "custom"           # User-defined events


class ReminderType(str, Enum):
    """Types of reminders supported."""
    EMAIL = "email"
    # Future: SMS = "sms", PUSH = "push"


class EventStatus(str, Enum):
    """Status of an event."""
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class ReminderStatus(str, Enum):
    """Status of a reminder."""
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    SKIPPED = "skipped"


class TodoStatus(str, Enum):
    """Status of a to-do item."""
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TodoPriority(str, Enum):
    """Priority levels for to-do items."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# Default reminders per event type (minutes before event)
DEFAULT_REMINDERS = {
    EventType.SPORTS: [2880, 30],      # 2 days, 30 minutes
    EventType.TV_SHOW: [1440, 60],     # 1 day, 1 hour
    EventType.MOVIE: [10080, 1440],    # 1 week, 1 day
    EventType.CONCERT: [10080, 1440],  # 1 week, 1 day
    EventType.COMEDY: [10080, 1440],   # 1 week, 1 day
    EventType.CUSTOM: [1440],           # 1 day
}

# Event type descriptions
EVENT_TYPE_DESCRIPTIONS = {
    EventType.SPORTS: "Sports events (F1, racing, derby, etc.)",
    EventType.TV_SHOW: "TV series and show releases",
    EventType.MOVIE: "Movie releases and premieres",
    EventType.CONCERT: "Music performances and concerts",
    EventType.COMEDY: "Comedy shows and performances",
    EventType.CUSTOM: "User-defined custom events",
}
