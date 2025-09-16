from celery import shared_task
from django.utils import timezone
from .models import Reminder
from .utils import send_sms, send_email, send_whatsapp


@shared_task
def send_appointment_reminders():
    """
    Celery task to send appointment reminders (24 hours before)
    """
    from appointments.models import Appointment
    from django.utils import timezone
    from datetime import timedelta
    
    # Get appointments due for reminder (24 hours from now)
    tomorrow = timezone.now() + timedelta(hours=24)
    appointments = Appointment.objects.filter(
        scheduled_datetime__date=tomorrow.date(),
        status__in=['scheduled', 'confirmed'],
        reminder_sent=False
    )
    
    for appointment in appointments:
        # Create reminder record
        reminder = Reminder.objects.create(
            reminder_type='appointment',
            patient=appointment.patient,
            appointment=appointment,
            channel=appointment.patient.preferred_contact_method,
            message=generate_appointment_reminder_message(appointment),
            status='pending'
        )
        
        # Send reminder
        send_reminder_task.delay(reminder.id)
        
        # Mark appointment as reminder sent
        appointment.reminder_sent = True
        appointment.save()


@shared_task
def send_medication_reminders():
    """
    Celery task to send medication reminders (30 minutes before)
    """
    from medications.models import Medication
    from django.utils import timezone
    
    # Get medications due for reminder
    now = timezone.now()
    current_time = now.time()
    
    medications = Medication.objects.filter(
        is_active=True,
        reminder_time__lte=current_time,
        start_date__lte=now.date(),
        end_date__gte=now.date()
    )
    
    for medication in medications:
        # Create reminder record
        reminder = Reminder.objects.create(
            reminder_type='medication',
            patient=medication.patient,
            medication=medication,
            channel=medication.patient.preferred_contact_method,
            message=generate_medication_reminder_message(medication),
            status='pending'
        )
        
        # Send reminder
        send_reminder_task.delay(reminder.id)


@shared_task
def send_reminder_task(reminder_id, custom_message=''):
    """
    Celery task to send a specific reminder
    """
    try:
        reminder = Reminder.objects.get(id=reminder_id)
        
        # Use custom message if provided, otherwise use generated message
        message = custom_message if custom_message else reminder.message
        
        # Send based on channel
        success = False
        if reminder.channel == 'sms':
            success = send_sms(reminder.patient.phone_number, message)
        elif reminder.channel == 'email':
            success = send_email(reminder.patient.email, message)
        elif reminder.channel == 'whatsapp':
            success = send_whatsapp(reminder.patient.phone_number, message)
        
        # Update reminder status
        if success:
            reminder.status = 'sent'
            reminder.sent_at = timezone.now()
        else:
            reminder.status = 'failed'
            reminder.error_message = 'Failed to send reminder'
        
        reminder.save()
        
    except Reminder.DoesNotExist:
        pass
    except Exception as e:
        reminder.status = 'failed'
        reminder.error_message = str(e)
        reminder.save()


def generate_appointment_reminder_message(appointment):
    """
    Generate appointment reminder message
    """
    from hospital.models import Hospital
    
    hospital = Hospital.objects.first()
    patient = appointment.patient
    
    message = f"""🏥 {hospital.name if hospital else 'Hospital'} Reminder

Hello {patient.first_name},

Your appointment with Dr. {appointment.doctor_name} is scheduled for:
📅 {appointment.scheduled_datetime.strftime('%B %d, %Y')} at {appointment.scheduled_datetime.strftime('%I:%M %p')}

Appointment Type: {appointment.get_appointment_type_display()}

Please bring your current medications and any relevant medical documents.

Special Instructions:
{appointment.special_instructions if appointment.special_instructions else 'None'}

Contact us: {hospital.phone if hospital else 'N/A'}
Address: {hospital.address if hospital else 'N/A'}"""
    
    return message.strip()


def generate_medication_reminder_message(medication):
    """
    Generate medication reminder message
    """
    from hospital.models import Hospital
    
    hospital = Hospital.objects.first()
    patient = medication.patient
    
    message = f"""🏥 {hospital.name if hospital else 'Hospital'} Medication Reminder

Hello {patient.first_name},

It's time to take your medication:

💊 {medication.drug_name}
Dosage: {medication.dosage}
Instructions: {medication.instructions}

If you have any questions, call us at {hospital.phone if hospital else 'N/A'}"""
    
    return message.strip()
