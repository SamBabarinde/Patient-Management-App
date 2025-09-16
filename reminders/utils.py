from django.conf import settings
from twilio.rest import Client
from django.core.mail import send_mail
import logging

logger = logging.getLogger(__name__)


def send_sms(phone_number, message):
    """
    Send SMS using Twilio
    """
    try:
        if not all([settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN, settings.TWILIO_PHONE_NUMBER]):
            logger.warning("Twilio credentials not configured")
            return False
        
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=message,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        
        logger.info(f"SMS sent successfully: {message.sid}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send SMS: {str(e)}")
        return False


def send_email(email, message):
    """
    Send email using Django's email backend
    """
    try:
        if not email:
            logger.warning("No email address provided")
            return False
        
        send_mail(
            subject='Hospital Reminder',
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        
        logger.info(f"Email sent successfully to {email}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email: {str(e)}")
        return False


def send_whatsapp(phone_number, message):
    """
    Send WhatsApp message (placeholder for future implementation)
    """
    try:
        # This is a placeholder for WhatsApp integration
        # You would need to implement actual WhatsApp API integration
        logger.info(f"WhatsApp message would be sent to {phone_number}: {message}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send WhatsApp message: {str(e)}")
        return False
