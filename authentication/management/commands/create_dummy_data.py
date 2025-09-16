from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from patients.models import Patient
from appointments.models import Appointment
from medications.models import Medication
from hospital.models import Hospital
from datetime import date, datetime, timedelta
import random

User = get_user_model()


class Command(BaseCommand):
    help = 'Create dummy data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating dummy data...')
        
        # Create hospital
        hospital, created = Hospital.objects.get_or_create(
            name='General Hospital',
            defaults={
                'address': '123 Main Street, City, State 12345',
                'phone': '+1-555-0123',
                'email': 'info@generalhospital.com',
                'website': 'https://generalhospital.com',
                'appointment_reminder_hours': 24,
                'medication_reminder_minutes': 30,
                'opening_time': '09:00',
                'closing_time': '17:00',
                'working_days': [0, 1, 2, 3, 4],  # Monday to Friday
                'is_active': True
            }
        )
        
        if created:
            self.stdout.write(f'Created hospital: {hospital.name}')
        else:
            self.stdout.write(f'Hospital already exists: {hospital.name}')
        
        # Create manager user
        manager, created = User.objects.get_or_create(
            username='manager',
            defaults={
                'email': 'manager@hospital.com',
                'first_name': 'John',
                'last_name': 'Manager',
                'role': 'manager',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            manager.set_password('manager123')
            manager.save()
            self.stdout.write(f'Created manager user: {manager.username}')
        else:
            self.stdout.write(f'Manager user already exists: {manager.username}')
        
        # Create admin users
        admin_users = []
        for i in range(3):
            admin, created = User.objects.get_or_create(
                username=f'admin{i+1}',
                defaults={
                    'email': f'admin{i+1}@hospital.com',
                    'first_name': f'Admin{i+1}',
                    'last_name': 'User',
                    'role': 'admin',
                    'created_by': manager,
                    'permissions': {
                        'manage_patients': True,
                        'send_reminders': True,
                        'view_all_patients': False
                    }
                }
            )
            if created:
                admin.set_password('admin123')
                admin.save()
                admin_users.append(admin)
                self.stdout.write(f'Created admin user: {admin.username}')
            else:
                admin_users.append(admin)
                self.stdout.write(f'Admin user already exists: {admin.username}')
        
        # Create dummy patients
        patient_data = [
            {
                'first_name': 'Alice', 'last_name': 'Johnson', 'date_of_birth': date(1985, 3, 15),
                'gender': 'female', 'phone_number': '+1-555-0001', 'email': 'alice.johnson@email.com',
                'address': '456 Oak Street, City, State 12345', 'blood_type': 'A+',
                'allergies': 'Penicillin, Shellfish', 'medical_conditions': 'Hypertension, Diabetes Type 2'
            },
            {
                'first_name': 'Bob', 'last_name': 'Smith', 'date_of_birth': date(1978, 7, 22),
                'gender': 'male', 'phone_number': '+1-555-0002', 'email': 'bob.smith@email.com',
                'address': '789 Pine Avenue, City, State 12345', 'blood_type': 'O+',
                'allergies': 'None', 'medical_conditions': 'Asthma'
            },
            {
                'first_name': 'Carol', 'last_name': 'Davis', 'date_of_birth': date(1992, 11, 8),
                'gender': 'female', 'phone_number': '+1-555-0003', 'email': 'carol.davis@email.com',
                'address': '321 Elm Drive, City, State 12345', 'blood_type': 'B+',
                'allergies': 'Latex', 'medical_conditions': 'None'
            },
            {
                'first_name': 'David', 'last_name': 'Wilson', 'date_of_birth': date(1965, 1, 30),
                'gender': 'male', 'phone_number': '+1-555-0004', 'email': 'david.wilson@email.com',
                'address': '654 Maple Lane, City, State 12345', 'blood_type': 'AB-',
                'allergies': 'Peanuts, Tree nuts', 'medical_conditions': 'Heart Disease, High Cholesterol'
            },
            {
                'first_name': 'Eva', 'last_name': 'Brown', 'date_of_birth': date(1988, 9, 12),
                'gender': 'female', 'phone_number': '+1-555-0005', 'email': 'eva.brown@email.com',
                'address': '987 Cedar Court, City, State 12345', 'blood_type': 'A-',
                'allergies': 'None', 'medical_conditions': 'Pregnancy'
            }
        ]
        
        patients = []
        for i, data in enumerate(patient_data):
            patient, created = Patient.objects.get_or_create(
                patient_id=f'PAT{i+1:03d}',
                defaults={
                    **data,
                    'emergency_contact': f'{data["first_name"]} Emergency Contact',
                    'emergency_phone': f'+1-555-{1000+i}',
                    'assigned_admin': admin_users[i % len(admin_users)],
                    'preferred_contact_method': random.choice(['phone', 'email', 'sms']),
                    'insurance_provider': random.choice(['Blue Cross', 'Aetna', 'Cigna', 'UnitedHealth']),
                    'insurance_number': f'INS{i+1:06d}'
                }
            )
            if created:
                patients.append(patient)
                self.stdout.write(f'Created patient: {patient.get_full_name()}')
            else:
                patients.append(patient)
                self.stdout.write(f'Patient already exists: {patient.get_full_name()}')
        
        # Create dummy appointments
        doctors = ['Dr. Sarah Johnson', 'Dr. Michael Chen', 'Dr. Emily Rodriguez', 'Dr. James Wilson']
        appointment_types = ['consultation', 'follow_up', 'checkup', 'emergency']
        
        for i in range(10):
            patient = random.choice(patients)
            appointment_date = datetime.now() + timedelta(days=random.randint(-30, 30))
            
            appointment, created = Appointment.objects.get_or_create(
                patient=patient,
                scheduled_datetime=appointment_date,
                defaults={
                    'doctor_name': random.choice(doctors),
                    'appointment_type': random.choice(appointment_types),
                    'duration': random.choice([30, 45, 60]),
                    'status': random.choice(['scheduled', 'confirmed', 'completed', 'cancelled']),
                    'notes': f'Appointment notes for {patient.get_full_name()}',
                    'special_instructions': f'Special instructions for {patient.get_full_name()}',
                    'created_by': random.choice(admin_users),
                    'reminder_sent': random.choice([True, False])
                }
            )
            if created:
                self.stdout.write(f'Created appointment: {appointment}')
        
        # Create dummy medications
        medications = [
            {'drug_name': 'Lisinopril', 'dosage': '10mg', 'frequency': 'once_daily'},
            {'drug_name': 'Metformin', 'dosage': '500mg', 'frequency': 'twice_daily'},
            {'drug_name': 'Atorvastatin', 'dosage': '20mg', 'frequency': 'once_daily'},
            {'drug_name': 'Amlodipine', 'dosage': '5mg', 'frequency': 'once_daily'},
            {'drug_name': 'Omeprazole', 'dosage': '20mg', 'frequency': 'once_daily'},
            {'drug_name': 'Albuterol', 'dosage': '90mcg', 'frequency': 'as_needed'},
            {'drug_name': 'Warfarin', 'dosage': '5mg', 'frequency': 'once_daily'},
            {'drug_name': 'Furosemide', 'dosage': '40mg', 'frequency': 'once_daily'}
        ]
        
        for patient in patients:
            for i in range(random.randint(1, 3)):
                med_data = random.choice(medications)
                start_date = date.today() - timedelta(days=random.randint(1, 30))
                end_date = start_date + timedelta(days=random.randint(30, 90))
                
                medication, created = Medication.objects.get_or_create(
                    patient=patient,
                    drug_name=med_data['drug_name'],
                    defaults={
                        'dosage': med_data['dosage'],
                        'frequency': med_data['frequency'],
                        'start_date': start_date,
                        'end_date': end_date,
                        'instructions': f'Take {med_data["dosage"]} {med_data["frequency"]}',
                        'prescribed_by': random.choice(doctors),
                        'is_active': random.choice([True, False]),
                        'reminder_time': f'{random.randint(8, 18):02d}:{random.choice([0, 30]):02d}'
                    }
                )
                if created:
                    self.stdout.write(f'Created medication: {medication}')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created dummy data!')
        )
