import requests
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

class BrevoEmailService:
    """
    Service to handle email sending through Brevo (Sendinblue) API.
    """
    
    API_URL = "https://api.brevo.com/v3/smtp/email"

    @classmethod
    def send_email(cls, to_email, subject, text_content, html_content=None, sender_name=None, sender_email=None):
        """
        Sends a transactional email via Brevo API.
        """
        if not settings.BREVO_API_KEY:
            logger.error("BREVO_API_KEY is not configured.")
            return False, "BREVO_API_KEY not configured"

        headers = {
            "accept": "application/json",
            "api-key": settings.BREVO_API_KEY,
            "content-type": "application/json"
        }

        payload = {
            "sender": {
                "name": sender_name or settings.BREVO_SENDER_NAME,
                "email": sender_email or settings.BREVO_SENDER_EMAIL
            },
            "to": [
                {
                    "email": to_email
                }
            ],
            "subject": subject,
            "textContent": text_content
        }

        if html_content:
            payload["htmlContent"] = html_content

        try:
            response = requests.post(cls.API_URL, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            return True, response.json()
        except requests.exceptions.HTTPError as e:
            error_msg = f"Brevo API error: {response.text}"
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"Failed to send email via Brevo: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

    @classmethod
    def send_report_email(cls, to_email, subject, text_content, attachment_content, attachment_name, html_content=None):
        """
        Sends an email with a PDF attachment via Brevo.
        """
        import base64

        if not settings.BREVO_API_KEY:
            logger.error("BREVO_API_KEY is not configured.")
            return False, "BREVO_API_KEY not configured"

        headers = {
            "accept": "application/json",
            "api-key": settings.BREVO_API_KEY,
            "content-type": "application/json"
        }

        # Brevo expects base64 encoded content for attachments
        encoded_content = base64.b64encode(attachment_content).decode('utf-8')

        payload = {
            "sender": {
                "name": settings.BREVO_SENDER_NAME,
                "email": settings.BREVO_SENDER_EMAIL
            },
            "to": [{"email": to_email}],
            "subject": subject,
            "textContent": text_content,
            "attachment": [
                {
                    "content": encoded_content,
                    "name": attachment_name
                }
            ]
        }

        if html_content:
            payload["htmlContent"] = html_content

        try:
            response = requests.post(cls.API_URL, headers=headers, json=payload, timeout=15)
            response.raise_for_status()
            return True, response.json()
        except Exception as e:
            error_msg = f"Failed to send email with attachment via Brevo: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
