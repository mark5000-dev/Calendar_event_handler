"""
APScheduler background job scheduler for reminders.
This is the heart of the reminder system - runs in-process with FastAPI.
"""
import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.constants import ReminderStatus, EventStatus
from app.models import Reminder, Event, User
from app.notifications.email_service import EmailService

logger = logging.getLogger(__name__)
settings = get_settings()


class ReminderScheduler:
    """Manages reminder scheduling and execution."""

    def __init__(self):
        """Initialize scheduler."""
        self.scheduler: AsyncIOScheduler = None
        self.email_service = EmailService()

    def initialize(self) -> AsyncIOScheduler:
        """
        Initialize and return AsyncIO scheduler.
        Called during FastAPI startup.
        
        Returns:
            Configured AsyncIOScheduler instance
        """
        if settings.SCHEDULER_ENABLED:
            self.scheduler = AsyncIOScheduler(timezone=settings.SCHEDULER_TIMEZONE)
            logger.info("APScheduler initialized")
            return self.scheduler
        else:
            logger.warning("APScheduler is disabled")
            return None

    async def start_scheduler(self) -> None:
        """
        Start the scheduler with the reminder checking job.
        Called during FastAPI startup.
        """
        if not self.scheduler or not settings.SCHEDULER_ENABLED:
            logger.warning("Scheduler not initialized or disabled")
            return

        try:
            # Add job to check reminders every N minutes
            self.scheduler.add_job(
                self.check_and_process_reminders,
                IntervalTrigger(minutes=settings.REMINDER_CHECK_INTERVAL),
                id="check_reminders",
                name="Check and process pending reminders",
                replace_existing=True,
                max_instances=1,  # Only one instance of this job at a time
            )

            self.scheduler.start()
            logger.info(
                f"Scheduler started. Will check reminders every "
                f"{settings.REMINDER_CHECK_INTERVAL} minutes"
            )

        except Exception as e:
            logger.error(f"Failed to start scheduler: {str(e)}")
            raise

    async def shutdown_scheduler(self) -> None:
        """
        Shutdown the scheduler.
        Called during FastAPI shutdown.
        """
        if self.scheduler and self.scheduler.running:
            try:
                self.scheduler.shutdown()
                logger.info("Scheduler shut down successfully")
            except Exception as e:
                logger.error(f"Error shutting down scheduler: {str(e)}")

    async def check_and_process_reminders(
        self,
        db_session: AsyncSession = None,
    ) -> None:
        """
        Main job: Check for pending reminders and send notifications.
        
        This is called every N minutes by the scheduler.
        
        Args:
            db_session: Database session (will be created if not provided)
        """
        from app.core.database import AsyncSessionLocal

        session = db_session or AsyncSessionLocal()
        
        try:
            now = datetime.now(timezone.utc)
            
            # Find all pending reminders where trigger time is now or in the past
            stmt = select(Reminder, Event, User).join(
                Event, Reminder.event_id == Event.id
            ).join(
                User, Event.user_id == User.id
            ).where(
                and_(
                    Reminder.status == ReminderStatus.PENDING,
                    Event.status == EventStatus.SCHEDULED,
                    # Reminder should trigger: event_time - minutes_before <= now
                    (Event.start_time - timedelta(minutes=Reminder.minutes_before)) <= now,
                )
            )

            result = await session.execute(stmt)
            reminders_to_send = result.all()

            if not reminders_to_send:
                logger.debug(f"No pending reminders to send at {now}")
                return

            logger.info(f"Found {len(reminders_to_send)} reminders to send")

            for reminder, event, user in reminders_to_send:
                await self._send_reminder(
                    session=session,
                    reminder=reminder,
                    event=event,
                    user=user,
                )

            await session.commit()

        except Exception as e:
            logger.error(f"Error in reminder checker: {str(e)}")
            await session.rollback()

        finally:
            if not db_session:
                await session.close()

    async def _send_reminder(
        self,
        session: AsyncSession,
        reminder: Reminder,
        event: Event,
        user: User,
    ) -> None:
        """
        Send a single reminder notification.
        
        Args:
            session: Database session
            reminder: Reminder record
            event: Event record
            user: User record
        """
        try:
            # Format event time for display
            event_time = event.start_time.strftime("%Y-%m-%d %H:%M %Z")
            
            # Calculate reminder text (e.g., "2 days before")
            reminder_text = self._format_reminder_text(reminder.minutes_before)

            # Send email
            email_sent = await self.email_service.send_reminder_email(
                to_email=user.email,
                event_title=event.title,
                event_time=event_time,
                reminder_text=reminder_text,
            )

            # Update reminder status
            if email_sent:
                reminder.status = ReminderStatus.SENT
                reminder.sent_at = datetime.now(timezone.utc)
                logger.info(f"Reminder sent for event: {event.title} to {user.email}")
            else:
                reminder.status = ReminderStatus.FAILED
                reminder.error_message = "Failed to send email via SendGrid"
                logger.warning(
                    f"Failed to send reminder for event: {event.title} to {user.email}"
                )

            # Mark as processed
            reminder.updated_at = datetime.now(timezone.utc)

        except Exception as e:
            logger.error(f"Error sending reminder: {str(e)}")
            reminder.status = ReminderStatus.FAILED
            reminder.error_message = str(e)
            reminder.updated_at = datetime.now(timezone.utc)

    @staticmethod
    def _format_reminder_text(minutes_before: int) -> str:
        """
        Format minutes into human-readable reminder text.
        
        Args:
            minutes_before: Number of minutes before event
            
        Returns:
            Human-readable string
        """
        if minutes_before < 60:
            return f"{minutes_before} minutes before"
        elif minutes_before < 1440:  # 24 hours
            hours = minutes_before // 60
            return f"{hours} hour{'s' if hours > 1 else ''} before"
        else:
            days = minutes_before // 1440
            return f"{days} day{'s' if days > 1 else ''} before"


# Global scheduler instance
reminder_scheduler = ReminderScheduler()
