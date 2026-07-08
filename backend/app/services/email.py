import logging

import resend

from app.core.config import settings
from app.services.notification_email import get_all_emails as get_notification_emails

logger = logging.getLogger(__name__)

FROM_ADDRESS = "Alma Immigration Law <noreply@algostones.com>"


def send_prospect_confirmation(email: str, first_name: str) -> None:
    update_url = f"{settings.FRONTEND_URL}/apply/update"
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
                    "If you need to update your information, you can do so here:\n"
                    f"{update_url}\n\n"
                    "Best regards,\nAlma Immigration Law"
                ),
            }
        )
    except Exception:
        logger.error("Failed to send confirmation email to %s", email, exc_info=True)


def send_attorney_notification(first_name: str, last_name: str, email: str) -> None:
    recipients = get_notification_emails()
    if not recipients and settings.ATTORNEY_NOTIFICATION_EMAIL:
        recipients = [settings.ATTORNEY_NOTIFICATION_EMAIL]

    if not recipients:
        logger.warning("No attorney notification emails configured, skipping notification")
        return

    try:
        resend.api_key = settings.RESEND_API_KEY
        resend.Emails.send(
            {
                "from": FROM_ADDRESS,
                "to": recipients,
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
