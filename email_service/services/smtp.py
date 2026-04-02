from django.core.mail import EmailMultiAlternatives
from django.conf import settings
import logging
from .base import BaseEmailAdapter, EmailMessage

logger = logging.getLogger(__name__)

class SMTPEmailAdapter(BaseEmailAdapter):
    """
    Email adapter for SMTP sending using Django's core mail.
    """
    
    def send(self, message: EmailMessage) -> bool:
        try:
            from_email = message.from_email or settings.DEFAULT_FROM_EMAIL
            
            email = EmailMultiAlternatives(
                subject=message.subject,
                body=message.body,
                from_email=from_email,
                to=message.to,
                cc=message.cc,
                bcc=message.bcc,
            )
            
            if message.html_body:
                email.attach_alternative(message.html_body, "text/html")
                
            if message.attachments:
                for attachment in message.attachments:
                    # Assuming attachment is a tuple of (filename, content, mimetype)
                    # or just passed directly if compatible with attach()
                    email.attach(*attachment)
            
            email.send(fail_silently=False)
            return True
            
        except Exception as e:
            import traceback
            logger.error(f"Failed to send email via SMTP: {str(e)}\n{traceback.format_exc()}")
            return False
