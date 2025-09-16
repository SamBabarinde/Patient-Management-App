from django.db import models
from django.contrib.auth import get_user_model
from patients.models import Patient
from appointments.models import Appointment
from medications.models import Medication

User = get_user_model()


class Reminder(models.Model):
    """
    Model for tracking sent reminders
    """
    REMINDER_TYPE_CHOICES = [
        ('appointment', 'Appointment'),
        ('medication', 'Medication'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('delivered', 'Delivered'),
        ('failed', 'Failed'),
    ]
    
    CHANNEL_CHOICES = [
        ('sms', 'SMS'),
        ('email', 'Email'),
        ('whatsapp', 'WhatsApp'),
        ('call', 'Call'),
    ]
    
    reminder_type = models.CharField(
        max_length=20, 
        choices=REMINDER_TYPE_CHOICES
    )
    patient = models.ForeignKey(
        Patient, 
        on_delete=models.CASCADE,
        related_name='reminders'
    )
    appointment = models.ForeignKey(
        Appointment, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='reminders'
    )
    medication = models.ForeignKey(
        Medication, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='reminders'
    )
    message = models.TextField()
    channel = models.CharField(
        max_length=20, 
        choices=CHANNEL_CHOICES,
        default='sms'
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES,
        default='pending'
    )
    sent_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    sent_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='sent_reminders'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'reminders_reminder'
        verbose_name = 'Reminder'
        verbose_name_plural = 'Reminders'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.reminder_type} reminder for {self.patient.get_full_name()}"
