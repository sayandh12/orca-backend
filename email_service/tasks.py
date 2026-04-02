import logging
from .services.brevo_service import BrevoEmailService
from celery import shared_task

logger = logging.getLogger(__name__)

# Note: Once Celery is configured, add @shared_task decorator here
@shared_task
def send_brevo_email_task(to_email, subject, text_content, html_content=None):
    """
    Task to send an email via Brevo.
    """
    logger.info(f"Starting email task for {to_email}")
    success, result = BrevoEmailService.send_email(
        to_email=to_email,
        subject=subject,
        text_content=text_content,
        html_content=html_content
    )
    
    if success:
        logger.info(f"Email sent successfully to {to_email}")
    else:
        logger.error(f"Failed to send email to {to_email}: {result}")
    
    return success


@shared_task
def send_brevo_report_task(to_email, subject, text_content, attachment_content, attachment_name, html_content=None):
    """
    Task to send a report with attachment via Brevo.
    """
    logger.info(f"Starting report email task for {to_email}")
    import base64
    
    # The attachment_content comes in as a base64 string from Celery to avoid JSON serialization errors with bytes.
    # We must decode it back into bytes before passing to BrevoEmailService because
    # BrevoEmailService.send_report_email expects bytes.
    attachment_bytes = base64.b64decode(attachment_content)

    success, result = BrevoEmailService.send_report_email(
        to_email=to_email,
        subject=subject,
        text_content=text_content,
        attachment_content=attachment_bytes,
        attachment_name=attachment_name,
        html_content=html_content
    )
    
    if success:
        logger.info(f"Report email sent successfully to {to_email}")
    else:
        logger.error(f"Failed to send report email to {to_email}: {result}")
    
    return success


@shared_task
def send_brevo_otp_task(to_email, otp):
    """
    Task to send an OTP via Brevo.
    """
    logger.info(f"Starting OTP task for {to_email}")
    
    subject = "Your Verification Code"
    text_content = f"Your verification code is {otp}."
    html_content = f"<p>Your verification code is <strong>{otp}</strong>.</p>"
    
    success, result = BrevoEmailService.send_email(
        to_email=to_email,
        subject=subject,
        text_content=text_content,
        html_content=html_content
    )
    
    if success:
        logger.info(f"OTP sent successfully to {to_email}")
    else:
        logger.error(f"Failed to send OTP to {to_email}: {result}")
    
    return success