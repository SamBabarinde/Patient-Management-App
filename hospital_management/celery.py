"""
Celery configuration for hospital_management project.
"""
import os
from celery import Celery

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital_management.settings')

app = Celery('hospital_management')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Beat schedule for periodic tasks
app.conf.beat_schedule = {
    'appointment-reminders': {
        'task': 'reminders.tasks.send_appointment_reminders',
        'schedule': 60.0 * 60 * 9,  # Daily at 9 AM
    },
    'medication-reminders': {
        'task': 'reminders.tasks.send_medication_reminders',
        'schedule': 30.0 * 60,  # Every 30 minutes
    },
}

app.conf.timezone = 'UTC'
