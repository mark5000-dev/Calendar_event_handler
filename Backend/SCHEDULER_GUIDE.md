# APScheduler Detailed Implementation Guide

## Overview

APScheduler is a background job scheduler that runs **in-process** with FastAPI. This is perfect for the MVP because:
- ✅ **No external dependencies** - No separate Celery worker needed
- ✅ **Always-on** - Fly.io free tier keeps the server running 24/7
- ✅ **Simple** - Easy to understand and debug
- ✅ **Cost-effective** - $0 additional cost

## Architecture

```
FastAPI Application
│
├─ Main Thread (HTTP requests)
│
└─ Scheduler Thread (Background jobs)
   └─ APScheduler (AsyncIOScheduler)
      └─ Job: check_and_process_reminders (runs every 5 minutes)
         └─ Database query → SendGrid email → Update status
```

## Startup Flow

### 1. Application Initialization
```python
# app/main.py - lifespan context manager

async def lifespan(app: FastAPI):
    # STARTUP
    logger.info("Starting application...")
    
    # Initialize database
    await init_db()
    
    # Initialize and start scheduler
    scheduler = reminder_scheduler.initialize()
    await reminder_scheduler.start_scheduler()
    
    yield  # Application is now running
    
    # SHUTDOWN
    await reminder_scheduler.shutdown_scheduler()
    await close_db()
```

### 2. Scheduler Initialization
```python
# app/workers/scheduler.py

class ReminderScheduler:
    def initialize(self) -> AsyncIOScheduler:
        """Create scheduler instance"""
        self.scheduler = AsyncIOScheduler(timezone=settings.SCHEDULER_TIMEZONE)
        return self.scheduler
    
    async def start_scheduler(self) -> None:
        """Add jobs and start scheduler"""
        self.scheduler.add_job(
            self.check_and_process_reminders,
            IntervalTrigger(minutes=settings.REMINDER_CHECK_INTERVAL),
            id="check_reminders",
            max_instances=1,  # Prevent concurrent execution
        )
        self.scheduler.start()
```

## Main Job: check_and_process_reminders()

This job runs every N minutes (default: 5) and processes all pending reminders.

### Logic Flow

```python
async def check_and_process_reminders(db_session):
    """
    Every 5 minutes:
    1. Get current UTC time
    2. Query: reminders where status=PENDING AND trigger_time <= now
    3. For each reminder:
       - Send email via SendGrid
       - Update status to SENT or FAILED
    4. Commit database changes
    """
    
    now = datetime.now(timezone.utc)
    
    # SQL-like query:
    # SELECT reminder, event, user FROM reminders
    # JOIN events ON reminder.event_id = event.id
    # JOIN users ON event.user_id = user.id
    # WHERE reminder.status = 'pending'
    #   AND (event.start_time - reminder.minutes_before) <= now
    
    reminders = await get_pending_reminders()
    
    for reminder, event, user in reminders:
        # Send email
        email_sent = await email_service.send_reminder_email(...)
        
        # Update status
        if email_sent:
            reminder.status = ReminderStatus.SENT
            reminder.sent_at = now
        else:
            reminder.status = ReminderStatus.FAILED
```

## Detailed Trigger Calculation

### Example: F1 Race at May 15, 2:00 PM UTC

**Reminders:**
- 2880 minutes before (2 days)
- 30 minutes before

**Trigger times:**
```
May 13, 2:00 PM UTC: First reminder triggers
May 15, 1:30 PM UTC: Second reminder triggers
May 15, 2:00 PM UTC: Event occurs
```

### SQL Query (Simplified)

```sql
SELECT r.*, e.*, u.*
FROM reminders r
JOIN events e ON r.event_id = e.id
JOIN users u ON e.user_id = u.id
WHERE r.status = 'pending'
  AND e.status = 'scheduled'
  AND (e.start_time - INTERVAL '1 minute' * r.minutes_before) <= NOW()
ORDER BY e.start_time ASC
```

### Timestamp Example

```
Current time: May 13, 2:05 PM UTC

Event start_time:    2024-05-15 14:00:00 UTC
Reminder 1:          2024-05-15 14:00:00 - 2880 min = 2024-05-13 14:00:00
Reminder 2:          2024-05-15 14:00:00 - 30 min   = 2024-05-15 13:30:00

Comparison:
Is 2024-05-13 14:00:00 <= 2024-05-13 14:05:00? YES → Trigger first reminder
Is 2024-05-15 13:30:00 <= 2024-05-13 14:05:00? NO  → Skip second reminder

Next check at May 13, 2:10 PM (no new reminders)
...
Next check at May 15, 1:35 PM UTC
Is 2024-05-15 13:30:00 <= 2024-05-15 13:35:00? YES → Trigger second reminder
```

## Handling Different Timezones

### Current Implementation
- All timestamps stored in UTC
- Default: UTC timezone for scheduler
- User timezone handled on frontend

### Future Enhancement
```python
# In settings
user_timezone = await get_user_timezone(user_id)

# In reminder check
user_tz = pytz.timezone(user_timezone)
now_user_tz = datetime.now(user_tz)

# Trigger times calculated in user's timezone
trigger_time_user_tz = event.start_time.astimezone(user_tz)
```

## Error Handling

### Failed Reminders

If SendGrid email fails:
```python
reminder.status = ReminderStatus.FAILED
reminder.error_message = "SendGrid API error: Invalid API key"
```

**No retry yet** (for MVP simplicity)

### Database Failures

If database query fails:
```python
except Exception as e:
    logger.error(f"Reminder checker error: {str(e)}")
    await session.rollback()
    # Continue, next run will retry
```

## Email Template

```html
Subject: Reminder: {Event Title}

Body:
─────────────────────────
Event Reminder

Your event is coming up!

Event Title: {Title}
Time: {Start Time}
Reminder: {2 days before / 30 minutes before}
─────────────────────────

Check your calendar for more details.
```

## Configuration Parameters

### in .env:
```bash
# Scheduler toggle
SCHEDULER_ENABLED="true"

# Check interval in minutes
REMINDER_CHECK_INTERVAL=5

# Timezone
SCHEDULER_TIMEZONE="UTC"

# Default reminders per event type
DEFAULT_SPORT_REMINDERS="[2880, 30]"  # 2 days, 30 min
DEFAULT_CUSTOM_REMINDERS="[1440]"     # 1 day
```

### Tuning for Performance

**More frequent checks** (every 1 minute):
- Pro: Reminders sent sooner
- Con: More database queries
```python
REMINDER_CHECK_INTERVAL=1
```

**Less frequent checks** (every 15 minutes):
- Pro: Fewer database queries
- Con: Reminders delayed up to 15 min
```python
REMINDER_CHECK_INTERVAL=15
```

**Default (every 5 minutes):**
- Good balance between responsiveness and efficiency

## Monitoring

### Logging

Every run logged:
```
2024-05-13 14:05:00 INFO  check_and_process_reminders: Found 3 reminders to send
2024-05-13 14:05:01 INFO  Reminder sent for event: F1 Race to user@example.com
2024-05-13 14:10:00 INFO  check_and_process_reminders: No pending reminders
```

### Metrics to Track

```python
# In future implementation
metrics = {
    "reminders_checked": 100,
    "reminders_sent": 95,
    "reminders_failed": 2,
    "reminders_skipped": 3,
    "avg_email_latency_ms": 245,
}
```

## Testing Reminders Locally

### Manual Test

```python
# In Python shell
from app.workers.scheduler import reminder_scheduler
from app.core.database import AsyncSessionLocal

# Run check manually
async def test_reminders():
    db = AsyncSessionLocal()
    await reminder_scheduler.check_and_process_reminders(db)
    await db.close()

# Create test event with reminder
# Set start_time to now + 1 minute
# Add reminder with minutes_before=0
# Run test_reminders()
# Verify email sent
```

### Debug Mode

```python
# In config.py
logger.setLevel(logging.DEBUG)

# Detailed logging
logger.debug(f"Checking reminder: {reminder.id}")
logger.debug(f"Trigger time: {trigger_time}")
logger.debug(f"Current time: {now}")
```

## Scaling Considerations

### Current Capacity (MVP)
- **Up to 10,000** pending reminders per check
- **Up to 100** emails per check (SendGrid rate limit: 100/day free)
- **Every 5 minutes** = 2,000 emails/day potential
- **Actual**: Users won't create that many events initially

### When to Scale

**If you reach 10,000+ users:**
1. Split into batches: Check first 1000, then next 1000
2. Use Celery for parallel processing
3. Implement email queue with retry logic

### Future Enhancement: Task Queue

```python
# Instead of APScheduler doing everything
APScheduler:
  └─ Enqueue reminder jobs

Celery Worker:
  └─ Process jobs in parallel
  └─ With retry logic
  └─ Better error handling
```

## Production Checklist

- [x] Scheduler enabled in production
- [x] Email service configured with SendGrid
- [x] Database connection pooling
- [x] Error logging to stdout (Fly.io logs)
- [x] Health check endpoint
- [x] Timezone handling (UTC)
- [ ] Sentry integration for error tracking
- [ ] Custom email templates
- [ ] Reminder delivery analytics

## Troubleshooting

### Reminders not sending

1. **Check scheduler is running**
```bash
curl http://localhost:8000/health
# Check logs for "Scheduler started"
```

2. **Check SendGrid configuration**
```bash
# Verify API key set
echo $SENDGRID_API_KEY
# Test with curl
curl -X POST https://api.sendgrid.com/v3/mail/send \
  -H "Authorization: Bearer $SENDGRID_API_KEY" ...
```

3. **Check database has pending reminders**
```sql
SELECT COUNT(*) FROM reminders WHERE status = 'pending';
SELECT * FROM reminders WHERE status = 'pending' LIMIT 5;
```

4. **Check event times are in future**
```sql
SELECT *, (start_time - INTERVAL '1 minute' * minutes_before) as trigger_time
FROM reminders r
JOIN events e ON r.event_id = e.id
WHERE status = 'pending'
ORDER BY trigger_time ASC;
```

5. **Check logs**
```bash
# Local
tail -f app/main.log

# Fly.io
fly logs
```

### High latency

1. Increase `REMINDER_CHECK_INTERVAL` if database slow
2. Add database indexes if query takes > 100ms
3. Batch email sending if SendGrid rate limited

---

**Questions?** See [Backend README.md](README.md) or check code comments.
