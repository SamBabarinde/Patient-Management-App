// API Configuration
export const API_BASE_URL = '/api'
export const API_TIMEOUT = 10000

// Pagination
export const DEFAULT_PAGE_SIZE = 20
export const PAGE_SIZE_OPTIONS = [10, 20, 50, 100]

// Date Formats
export const DATE_FORMATS = {
  SHORT: 'MMM dd, yyyy',
  LONG: 'MMMM dd, yyyy',
  TIME: 'HH:mm',
  DATETIME: 'MMM dd, yyyy HH:mm',
  FULL_DATETIME: 'MMMM dd, yyyy HH:mm:ss',
} as const

// User Roles
export const USER_ROLES = {
  MANAGER: 'manager',
  ADMIN: 'admin',
} as const

// Departments
export const DEPARTMENTS = [
  'administration',
  'nursing',
  'medical',
  'pharmacy',
  'reception',
  'billing',
] as const

// Patient Genders
export const GENDERS = [
  'male',
  'female',
  'other',
] as const

// Blood Types
export const BLOOD_TYPES = [
  'A+',
  'A-',
  'B+',
  'B-',
  'AB+',
  'AB-',
  'O+',
  'O-',
] as const

// Contact Methods
export const CONTACT_METHODS = [
  'phone',
  'email',
  'sms',
  'whatsapp',
] as const

// Appointment Types
export const APPOINTMENT_TYPES = [
  'consultation',
  'follow_up',
  'checkup',
  'emergency',
  'surgery',
  'other',
] as const

// Appointment Statuses
export const APPOINTMENT_STATUSES = [
  'scheduled',
  'confirmed',
  'completed',
  'cancelled',
  'no_show',
] as const

// Payment Statuses
export const PAYMENT_STATUSES = [
  'pending',
  'paid',
  'partial',
  'cancelled',
] as const

// Medication Types
export const MEDICATION_TYPES = [
  'tablet',
  'capsule',
  'liquid',
  'injection',
  'cream',
  'ointment',
  'drops',
  'inhaler',
  'patch',
  'other',
] as const

// Medication Frequencies
export const MEDICATION_FREQUENCIES = [
  'once_daily',
  'twice_daily',
  'three_times_daily',
  'four_times_daily',
  'every_6_hours',
  'every_8_hours',
  'every_12_hours',
  'weekly',
  'monthly',
  'as_needed',
] as const

// Document Types
export const DOCUMENT_TYPES = [
  'id',
  'insurance',
  'medical_report',
  'lab_result',
  'prescription',
  'xray',
  'mri',
  'ct_scan',
  'other',
] as const

// Note Types
export const NOTE_TYPES = [
  'general',
  'symptom',
  'diagnosis',
  'treatment',
  'prescription',
  'follow_up',
  'vital',
  'other',
] as const

// Risk Levels
export const RISK_LEVELS = [
  'Low',
  'Medium',
  'High',
] as const

// Interaction Severities
export const INTERACTION_SEVERITIES = [
  'minor',
  'moderate',
  'major',
  'severe',
] as const

// Age Groups
export const AGE_GROUPS = [
  'Minor',
  'Adult',
  'Senior',
] as const

// BMI Categories
export const BMI_CATEGORIES = [
  'Underweight',
  'Normal',
  'Overweight',
  'Obese',
] as const

// File Upload
export const MAX_FILE_SIZE = 10 * 1024 * 1024 // 10MB
export const ALLOWED_FILE_TYPES = [
  'image/jpeg',
  'image/png',
  'image/gif',
  'application/pdf',
  'application/msword',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'text/plain',
] as const

// Chart Colors
export const CHART_COLORS = [
  '#3b82f6', // blue-500
  '#10b981', // emerald-500
  '#f59e0b', // amber-500
  '#ef4444', // red-500
  '#8b5cf6', // violet-500
  '#06b6d4', // cyan-500
  '#84cc16', // lime-500
  '#f97316', // orange-500
  '#ec4899', // pink-500
  '#6b7280', // gray-500
] as const

// Status Colors
export const STATUS_COLORS = {
  // Appointment statuses
  scheduled: '#3b82f6', // blue
  confirmed: '#10b981', // green
  completed: '#6b7280', // gray
  cancelled: '#ef4444', // red
  no_show: '#f59e0b', // amber
  
  // Payment statuses
  pending: '#f59e0b', // amber
  paid: '#10b981', // green
  partial: '#3b82f6', // blue
  
  // User statuses
  active: '#10b981', // green
  inactive: '#6b7280', // gray
  online: '#10b981', // green
  offline: '#6b7280', // gray
  
  // Risk levels
  low: '#10b981', // green
  medium: '#f59e0b', // amber
  high: '#ef4444', // red
  
  // Interaction severities
  minor: '#10b981', // green
  moderate: '#f59e0b', // amber
  major: '#f97316', // orange
  severe: '#ef4444', // red
} as const

// Breakpoints
export const BREAKPOINTS = {
  sm: '640px',
  md: '768px',
  lg: '1024px',
  xl: '1280px',
  '2xl': '1536px',
} as const

// Animation Durations
export const ANIMATION_DURATIONS = {
  fast: 150,
  normal: 300,
  slow: 500,
} as const

// Z-Index Values
export const Z_INDEX = {
  dropdown: 1000,
  sticky: 1020,
  fixed: 1030,
  modalBackdrop: 1040,
  modal: 1050,
  popover: 1060,
  tooltip: 1070,
  toast: 1080,
} as const

// Local Storage Keys
export const STORAGE_KEYS = {
  TOKEN: 'token',
  THEME: 'theme',
  USER_PREFERENCES: 'user_preferences',
  RECENT_SEARCHES: 'recent_searches',
  DASHBOARD_LAYOUT: 'dashboard_layout',
} as const

// API Endpoints
export const API_ENDPOINTS = {
  // Auth
  LOGIN: '/auth/login/',
  LOGOUT: '/auth/logout/',
  PROFILE: '/auth/profile/',
  USERS: '/auth/users/',
  SESSIONS: '/auth/sessions/',
  ACTIVITY_LOGS: '/auth/activity-logs/',
  
  // Patients
  PATIENTS: '/patients/',
  PATIENT_DOCUMENTS: '/patients/documents/',
  
  // Appointments
  APPOINTMENTS: '/appointments/',
  APPOINTMENT_NOTES: '/appointments/notes/',
  APPOINTMENT_TIMELINE: '/appointments/timeline/',
  
  // Medications
  MEDICATIONS: '/medications/',
  MEDICATION_INTERACTIONS: '/medications/interactions/',
  
  // Stats
  USER_STATS: '/auth/users/stats/',
  PATIENT_STATS: '/patients/stats/',
  APPOINTMENT_STATS: '/appointments/stats/',
  MEDICATION_STATS: '/medications/stats/',
} as const

// Validation Rules
export const VALIDATION_RULES = {
  PASSWORD_MIN_LENGTH: 8,
  USERNAME_MIN_LENGTH: 3,
  USERNAME_MAX_LENGTH: 30,
  PHONE_MIN_LENGTH: 10,
  PHONE_MAX_LENGTH: 15,
  NAME_MIN_LENGTH: 2,
  NAME_MAX_LENGTH: 50,
  DESCRIPTION_MAX_LENGTH: 1000,
  NOTES_MAX_LENGTH: 2000,
} as const

// Default Values
export const DEFAULT_VALUES = {
  APPOINTMENT_DURATION: 30, // minutes
  REMINDER_TIME_APPOINTMENT: 24, // hours before
  REMINDER_TIME_MEDICATION: 30, // minutes before
  PAGINATION_PAGE: 1,
  PAGINATION_SIZE: 20,
  SEARCH_DEBOUNCE: 300, // milliseconds
  AUTO_SAVE_INTERVAL: 5000, // milliseconds
} as const
