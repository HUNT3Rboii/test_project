"""Email service for sending transactional emails."""
from fastapi import BackgroundTasks
from app.core.config import settings

try:
    from resend import Resend
except ImportError:
    Resend = None


async def send_welcome_email(email: str, display_name: str) -> None:
    """Send welcome email to new student."""
    if not settings.resend_api_key:
        print(f"[DEBUG] Would send welcome email to {email}")
        return
    
    if not Resend:
        print(f"[DEBUG] Resend not installed, skipping email to {email}")
        return
    
    try:
        client = Resend(api_key=settings.resend_api_key)
        client.emails.send(
            {
                "from": settings.resend_from_email,
                "to": email,
                "subject": f"Welcome to CourseHub, {display_name}!",
                "html": f"""
                <h1>Welcome to CourseHub!</h1>
                <p>Hi {display_name},</p>
                <p>Your account has been successfully created. You can now explore and enroll in courses.</p>
                <p>Happy learning!</p>
                """,
            }
        )
    except Exception as e:
        print(f"[ERROR] Failed to send welcome email to {email}: {e}")
