import logging

import resend

from app.core.config import settings

logger = logging.getLogger(__name__)

FROM_ADDRESS = "Lead Management <onboarding@resend.dev>"


def send_prospect_confirmation(email: str, first_name: str) -> None:
    try:
        resend.api_key = settings.RESEND_API_KEY
        resend.Emails.send(
            {
                "from": FROM_ADDRESS,
                "to": [email],
                "subject": "We received your application",
                "text": (
                    f"Hi {first_name},\n\n"
                    "Thank you for submitting your application. "
                    "We have received your information and will be in touch shortly.\n\n"
                    "Best regards,\nLead Management Team"
                ),
            }
        )
    except Exception:
        logger.error("Failed to send confirmation email to %s", email, exc_info=True)


def send_attorney_notification(first_name: str, last_name: str, email: str) -> None:
    try:
        resend.api_key = settings.RESEND_API_KEY
        resend.Emails.send(
            {
                "from": FROM_ADDRESS,
                "to": [settings.ATTORNEY_NOTIFICATION_EMAIL],
                "subject": f"New Lead: {first_name} {last_name}",
                "text": (
                    f"A new lead has been submitted.\n\n"
                    f"Name: {first_name} {last_name}\n"
                    f"Email: {email}\n\n"
                    f"View all leads: {settings.FRONTEND_URL}/admin/leads"
                ),
            }
        )
    except Exception:
        logger.error(
            "Failed to send attorney notification for %s %s",
            first_name,
            last_name,
            exc_info=True,
        )
