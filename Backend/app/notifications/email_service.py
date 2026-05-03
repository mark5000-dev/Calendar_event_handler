"""
SendGrid email notification service.
Handles sending emails via SendGrid API.
"""
import logging
from typing import Optional

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class EmailService:
    """Service for sending emails via SendGrid."""

    def __init__(self):
        """Initialize SendGrid client."""
        if not settings.SENDGRID_API_KEY:
            logger.warning("SendGrid API key not configured")
            self.client = None
        else:
            self.client = SendGridAPIClient(settings.SENDGRID_API_KEY)

    async def send_reminder_email(
        self,
        to_email: str,
        event_title: str,
        event_time: str,
        reminder_text: str,
    ) -> bool:
        """
        Send reminder email.
        
        Args:
            to_email: Recipient email
            event_title: Event title
            event_time: Formatted event time
            reminder_text: Reminder message (e.g., "2 days before")
            
        Returns:
            True if sent, False otherwise
        """
        if not self.client:
            logger.warning(f"Cannot send email to {to_email}: SendGrid not configured")
            return False

        try:
            subject = f"Reminder: {event_title}"
            
            html_content = f"""
            <html>
                <body style="font-family: Arial, sans-serif;">
                    <h2>Event Reminder</h2>
                    <p>This is a reminder that your event is coming up!</p>
                    
                    <div style="background-color: #f0f0f0; padding: 15px; border-radius: 5px;">
                        <h3>{event_title}</h3>
                        <p><strong>Time:</strong> {event_time}</p>
                        <p><strong>Reminder:</strong> {reminder_text}</p>
                    </div>
                    
                    <p>Check your calendar for more details.</p>
                    <p>---<br/>Calendar Event Handler</p>
                </body>
            </html>
            """

            message = Mail(
                from_email=settings.SENDGRID_FROM_EMAIL,
                to_emails=to_email,
                subject=subject,
                html_content=html_content,
            )

            response = self.client.send(message)
            
            if 200 <= response.status_code < 300:
                logger.info(f"Reminder email sent to {to_email} for event: {event_title}")
                return True
            else:
                logger.error(f"Failed to send email: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Error sending email to {to_email}: {str(e)}")
            return False

    async def send_welcome_email(self, to_email: str, username: str) -> bool:
        """
        Send welcome email to new user.
        
        Args:
            to_email: Recipient email
            username: User's username
            
        Returns:
            True if sent, False otherwise
        """
        if not self.client:
            logger.warning(f"Cannot send email to {to_email}: SendGrid not configured")
            return False

        try:
            subject = "Welcome to Calendar Event Handler!"
            
            html_content = f"""
            <html>
                <body style="font-family: Arial, sans-serif;">
                    <h2>Welcome, {username}!</h2>
                    <p>Thank you for signing up for Calendar Event Handler.</p>
                    
                    <p>You can now:</p>
                    <ul>
                        <li>Add sporting events, concerts, and custom events</li>
                        <li>Manage your to-do list</li>
                        <li>Plan your meals</li>
                        <li>Get reminders for important events</li>
                    </ul>
                    
                    <p>Get started by logging in and adding your first event!</p>
                    <p>---<br/>Calendar Event Handler Team</p>
                </body>
            </html>
            """

            message = Mail(
                from_email=settings.SENDGRID_FROM_EMAIL,
                to_emails=to_email,
                subject=subject,
                html_content=html_content,
            )

            response = self.client.send(message)
            
            if 200 <= response.status_code < 300:
                logger.info(f"Welcome email sent to {to_email}")
                return True
            else:
                logger.error(f"Failed to send welcome email: {response.status_code}")
                return False

        except Exception as e:
            logger.error(f"Error sending welcome email to {to_email}: {str(e)}")
            return False
