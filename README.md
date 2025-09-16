# Hospital Management System

A comprehensive patient management system for hospitals with automated reminders, two-tier authorization, and offline capabilities.

## Features

- **Patient Management**: Complete patient profiles with photos, medical history, and contact information
- **Appointment Scheduling**: Timeline-based appointment management with status tracking
- **Medication Tracking**: Drug management with dosage, frequency, and reminder settings
- **Automated Reminders**: Celery-based automation for appointment (24h) and medication (30min) reminders
- **Two-Tier Authorization**: Manager (highest authority) and Admin (staff) roles
- **Offline Capability**: Service worker-based offline functionality
- **Dark/Light Theme**: CSS variable-based theming system

## Tech Stack

### Backend
- **Python**: 3.9+
- **Django**: 4.2+
- **Django REST Framework**: 3.14+
- **Celery**: 5.3+
- **Redis**: 7.0+
- **Database**: SQLite (development), PostgreSQL (production)

### Frontend
- **React**: 18+
- **TypeScript**: 5.0+
- **Redux Toolkit**: 1.9+
- **Material-UI**: 5.14+

## Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd hospital-manager-frontend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Setup
```bash
cp env.example .env
# Edit .env with your configuration
```

### 5. Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser
```bash
python manage.py createsuperuser
```

### 7. Create Dummy Data
```bash
python manage.py create_dummy_data
```

### 8. Start Development Server
```bash
python manage.py runserver
```

### 9. Start Celery Worker (in another terminal)
```bash
celery -A hospital_management worker --loglevel=info
```

### 10. Start Celery Beat (in another terminal)
```bash
celery -A hospital_management beat --loglevel=info
```

## API Endpoints

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET /api/auth/profile/` - User profile
- `GET /api/auth/users/` - List users (managers only)
- `POST /api/auth/users/` - Create user (managers only)

### Patients
- `GET /api/patients/` - List patients
- `POST /api/patients/` - Create patient
- `GET /api/patients/{id}/` - Get patient details
- `PUT /api/patients/{id}/` - Update patient
- `DELETE /api/patients/{id}/` - Delete patient

### Appointments
- `GET /api/appointments/` - List appointments
- `POST /api/appointments/` - Create appointment
- `GET /api/appointments/{id}/` - Get appointment details
- `PUT /api/appointments/{id}/` - Update appointment
- `DELETE /api/appointments/{id}/` - Delete appointment
- `GET /api/appointments/timeline/` - Get appointment timeline

### Medications
- `GET /api/medications/` - List medications
- `POST /api/medications/` - Create medication
- `GET /api/medications/{id}/` - Get medication details
- `PUT /api/medications/{id}/` - Update medication
- `DELETE /api/medications/{id}/` - Delete medication

### Reminders
- `GET /api/reminders/` - List reminders
- `POST /api/reminders/send/` - Send reminder
- `GET /api/reminders/{id}/` - Get reminder details

### Hospital
- `GET /api/hospital/` - Get hospital settings
- `PUT /api/hospital/{id}/` - Update hospital settings

### Notifications
- `GET /api/notifications/` - List notifications
- `POST /api/notifications/` - Create notification
- `PUT /api/notifications/{id}/` - Mark as read

## User Roles

### Manager
- Full system access
- Create/delete admin accounts
- Set admin permissions
- Manage hospital settings
- View all system data

### Admin
- Patient management
- Appointment scheduling
- Medication management
- Send reminders
- View assigned patients only

## Default Users

After running `create_dummy_data`:

- **Manager**: username=`manager`, password=`manager123`
- **Admin 1**: username=`admin1`, password=`admin123`
- **Admin 2**: username=`admin2`, password=`admin123`
- **Admin 3**: username=`admin3`, password=`admin123`

## Dummy Data

The system creates:
- 1 Hospital with basic settings
- 1 Manager user
- 3 Admin users
- 5 Patients with complete profiles
- 10 Appointments (past, present, future)
- 8+ Medications assigned to patients

## Development

### Running Tests
```bash
python manage.py test
```

### Code Quality
```bash
# Backend
black .
flake8 .

# Frontend (when implemented)
npm run lint
npm run test
```

### Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

## Production Deployment

### Environment Variables
Set the following in your production environment:

```bash
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com
DATABASE_URL=postgresql://user:password@localhost:5432/hospital_management
CELERY_BROKER_URL=redis://localhost:6379/0
EMAIL_HOST=smtp.gmail.com
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
TWILIO_PHONE_NUMBER=your-twilio-number
```

### Database Migration
```bash
python manage.py migrate
python manage.py collectstatic
```

### Start Services
```bash
# Django
gunicorn hospital_management.wsgi:application

# Celery Worker
celery -A hospital_management worker --loglevel=info

# Celery Beat
celery -A hospital_management beat --loglevel=info
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support, email support@hospitalmanagement.com or create an issue in the repository.
