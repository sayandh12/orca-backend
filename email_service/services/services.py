from django.conf import settings
from django.template.loader import render_to_string
from .base import BaseEmailAdapter, EmailMessage
from .smtp import SMTPEmailAdapter
from .brevo import BrevoEmailAdapter
from email_service.tasks import send_brevo_email_task

# Import other adapters as needed

class EmailService:
    _adapter: BaseEmailAdapter = None

    @classmethod
    def get_adapter(cls) -> BaseEmailAdapter:
        if cls._adapter is None:
            provider = settings.EMAIL_PROVIDER.upper()

            if provider == "BREVO":
                cls._adapter = BrevoEmailAdapter()
            elif provider == "SMTP" or provider == "CONSOLE":
                cls._adapter = SMTPEmailAdapter()
            else:
                raise ValueError(f"Unsupported EMAIL_PROVIDER: {provider}")

        return cls._adapter

    @classmethod
    def send_email(cls, message: EmailMessage) -> bool:
        """
        Send an email using the configured adapter.
        """
        return cls.get_adapter().send(message)

    @classmethod
    def send_otp(cls, email, otp):
        """
        Brevo implementation for sending OTP.
        """
        
        subject = "Your Verification Code"
        text_content = f"Your verification code is {otp}."
        html_content = f"<p>Your verification code is <strong>{otp}</strong>.</p>"
        
        # Send via Celery task asynchronously
        send_brevo_email_task.delay(
            to_email=email,
            subject=subject,
            text_content=text_content,
            html_content=html_content
        )
        
        # Assume task is queued successfully; actual failure will be logged by Celery worker
        return otp