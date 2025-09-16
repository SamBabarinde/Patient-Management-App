// Base API Response
export interface ApiResponse<T = any> {
  data: T
  message?: string
  status: number
}

export interface PaginatedResponse<T = any> {
  results: T[]
  total: number
  page: number
  page_size: number
  next?: string
  previous?: string
}

// User Types
export interface User {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  full_name: string
  display_name: string
  role: 'manager' | 'admin'
  department: string
  employee_id?: string
  phone_number?: string
  profile_picture?: string
  permissions: Record<string, boolean>
  permission_summary: UserPermissions
  is_active: boolean
  is_online: boolean
  created_by?: number
  created_by_name?: string
  last_login?: string
  last_login_ip?: string
  last_activity?: string
  role_display_with_department: string
  created_at: string
  updated_at: string
}

export interface UserPermissions {
  can_manage_users: boolean
  can_view_all_patients: boolean
  can_manage_patients: boolean
  can_send_reminders: boolean
  can_manage_appointments: boolean
  can_manage_medications: boolean
  can_view_reports: boolean
  can_manage_hospital_settings: boolean
}

export interface UserSession {
  id: number
  user: number
  user_name: string
  session_key: string
  session_key_short: string
  ip_address: string
  user_agent: string
  is_active: boolean
  is_expired: boolean
  created_at: string
  last_activity: string
  expires_at: string
}

export interface UserActivityLog {
  id: number
  user: number
  user_name: string
  action: string
  resource_type?: string
  resource_id?: string
  description: string
  ip_address: string
  user_agent: string
  created_at: string
}

// Patient Types
export interface Patient {
  id: number
  patient_id: string
  first_name: string
  last_name: string
  full_name: string
  age: number
  age_group: 'Minor' | 'Adult' | 'Senior'
  date_of_birth: string
  gender: 'male' | 'female' | 'other'
  phone_number?: string
  email?: string
  address: string
  emergency_contact: string
  emergency_phone: string
  blood_type?: string
  height?: number
  weight?: number
  bmi?: number
  bmi_category?: string
  allergies?: string
  has_allergies: boolean
  medical_conditions?: string
  has_medical_conditions: boolean
  medical_history?: string
  family_history?: string
  notes?: string
  current_medications?: string
  insurance_provider?: string
  insurance_number?: string
  photo?: string
  assigned_admin?: number
  assigned_admin_info?: User
  preferred_contact_method: 'phone' | 'email' | 'sms' | 'whatsapp'
  preferred_language: string
  reminder_preferences: Record<string, any>
  risk_level: 'Low' | 'Medium' | 'High'
  last_appointment?: {
    id: number
    doctor_name: string
    scheduled_datetime: string
    status: string
  }
  upcoming_appointments_count: number
  active_medications_count: number
  is_active: boolean
  created_at: string
  updated_at: string
  contact_info: string
  contact_display: string
}

export interface PatientDocument {
  id: number
  patient: number
  patient_name: string
  title: string
  document_type: 'id' | 'insurance' | 'medical_report' | 'lab_result' | 'prescription' | 'xray' | 'mri' | 'ct_scan' | 'other'
  file: string
  file_size: string
  file_extension: string
  description?: string
  uploaded_by?: number
  uploaded_by_name?: string
  uploaded_at: string
  is_active: boolean
}

// Appointment Types
export interface Appointment {
  id: number
  patient: number
  patient_info: Patient
  doctor_name: string
  appointment_type: 'consultation' | 'follow_up' | 'checkup' | 'emergency' | 'surgery' | 'other'
  scheduled_datetime: string
  duration: number
  duration_display: string
  status: 'scheduled' | 'confirmed' | 'completed' | 'cancelled' | 'no_show'
  status_color: string
  notes?: string
  special_instructions?: string
  room_number?: string
  cost?: number
  payment_status: 'pending' | 'paid' | 'partial' | 'cancelled'
  created_by: number
  created_by_info: User
  reminder_sent: boolean
  reminder_sent_at?: string
  confirmed_at?: string
  completed_at?: string
  cancelled_at?: string
  cancellation_reason?: string
  time_remaining?: string
  is_overdue: boolean
  is_today: boolean
  is_this_week: boolean
  priority_level: 'Low' | 'Medium' | 'High'
  can_be_cancelled: boolean
  can_be_rescheduled: boolean
  appointment_summary: {
    patient: string
    doctor: string
    type: string
    date: string
    time: string
    duration: string
    status: string
    room: string
  }
  created_at: string
  updated_at: string
}

export interface AppointmentNote {
  id: number
  appointment: number
  note_type: 'general' | 'symptom' | 'diagnosis' | 'treatment' | 'prescription' | 'follow_up' | 'vital' | 'other'
  title: string
  content: string
  created_by: number
  created_by_info: User
  is_private: boolean
  created_at: string
  updated_at: string
}

// Medication Types
export interface Medication {
  id: number
  patient: number
  patient_info: Patient
  drug_name: string
  generic_name?: string
  dosage: string
  dosage_display: string
  medication_type: 'tablet' | 'capsule' | 'liquid' | 'injection' | 'cream' | 'ointment' | 'drops' | 'inhaler' | 'patch' | 'other'
  frequency: 'once_daily' | 'twice_daily' | 'three_times_daily' | 'four_times_daily' | 'every_6_hours' | 'every_8_hours' | 'every_12_hours' | 'weekly' | 'monthly' | 'as_needed'
  frequency_display: string
  quantity: number
  total_quantity?: number
  start_date: string
  end_date?: string
  duration_days?: number
  days_remaining?: number
  is_about_to_expire: boolean
  instructions: string
  side_effects?: string
  contraindications?: string
  prescribed_by: string
  prescribed_by_user?: number
  prescribed_by_info?: User
  is_active: boolean
  reminder_time: string
  reminder_time_actual: string
  reminder_enabled: boolean
  cost_per_unit?: number
  total_cost?: number
  is_current: boolean
  can_be_taken_now: boolean
  next_dose_time?: string
  medication_summary: {
    drug_name: string
    generic_name: string
    dosage: string
    frequency: string
    start_date: string
    end_date: string
    prescribed_by: string
    is_active: boolean
    reminder_time: string
  }
  created_at: string
  updated_at: string
}

export interface MedicationInteraction {
  id: number
  medication1: number
  medication1_name: string
  medication2: number
  medication2_name: string
  severity: 'minor' | 'moderate' | 'major' | 'severe'
  severity_color: string
  description: string
  recommendation?: string
  created_at: string
}

// Statistics Types
export interface UserStats {
  total_users: number
  active_users: number
  online_users: number
  managers: number
  admins: number
  users_by_department: Record<string, number>
  recent_activities: UserActivityLog[]
}

export interface PatientStats {
  total_patients: number
  active_patients: number
  patients_by_gender: Record<string, number>
  patients_by_age_group: Record<string, number>
  patients_by_risk_level: Record<string, number>
  patients_with_allergies: number
  patients_with_medical_conditions: number
  recent_patients: Patient[]
}

export interface AppointmentStats {
  total_appointments: number
  today_appointments: number
  overdue_appointments: number
  appointments_by_status: Record<string, number>
  appointments_by_type: Record<string, number>
  appointments_by_doctor: Record<string, number>
  revenue_today: number
  revenue_this_month: number
}

export interface MedicationStats {
  total_medications: number
  active_medications: number
  medications_by_frequency: Record<string, number>
  medications_by_type: Record<string, number>
  expiring_soon: number
  total_cost: number
  interactions_count: number
}

// Search Types
export interface SearchParams {
  query: string
  search_fields?: string[]
  filters?: Record<string, any>
  ordering?: string
  page?: number
  page_size?: number
}

// Form Types
export interface LoginForm {
  username: string
  password: string
}

export interface UserCreateForm {
  username: string
  email: string
  first_name: string
  last_name: string
  role: 'manager' | 'admin'
  department: string
  employee_id?: string
  phone_number?: string
  permissions: Record<string, boolean>
  password: string
  password_confirm: string
}

export interface PatientCreateForm {
  first_name: string
  last_name: string
  date_of_birth: string
  gender: 'male' | 'female' | 'other'
  phone_number?: string
  email?: string
  address: string
  emergency_contact: string
  emergency_phone: string
  blood_type?: string
  height?: number
  weight?: number
  allergies?: string
  medical_conditions?: string
  medical_history?: string
  family_history?: string
  notes?: string
  current_medications?: string
  insurance_provider?: string
  insurance_number?: string
  photo?: File
  assigned_admin?: number
  preferred_contact_method: 'phone' | 'email' | 'sms' | 'whatsapp'
  preferred_language: string
  reminder_preferences: Record<string, any>
}

export interface AppointmentCreateForm {
  patient: number
  doctor_name: string
  appointment_type: 'consultation' | 'follow_up' | 'checkup' | 'emergency' | 'surgery' | 'other'
  scheduled_datetime: string
  duration: number
  notes?: string
  special_instructions?: string
  room_number?: string
  cost?: number
  payment_status: 'pending' | 'paid' | 'partial' | 'cancelled'
}

export interface MedicationCreateForm {
  patient: number
  drug_name: string
  generic_name?: string
  dosage: string
  medication_type: 'tablet' | 'capsule' | 'liquid' | 'injection' | 'cream' | 'ointment' | 'drops' | 'inhaler' | 'patch' | 'other'
  frequency: 'once_daily' | 'twice_daily' | 'three_times_daily' | 'four_times_daily' | 'every_6_hours' | 'every_8_hours' | 'every_12_hours' | 'weekly' | 'monthly' | 'as_needed'
  quantity: number
  total_quantity?: number
  start_date: string
  end_date?: string
  instructions: string
  side_effects?: string
  contraindications?: string
  prescribed_by: string
  prescribed_by_user?: number
  is_active: boolean
  reminder_time: string
  reminder_enabled: boolean
  cost_per_unit?: number
  total_cost?: number
}

// UI State Types
export interface UIState {
  theme: 'light' | 'dark'
  sidebarOpen: boolean
  loading: boolean
  notifications: Notification[]
}

export interface Notification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  message: string
  timestamp: number
  read: boolean
}

// API Error Types
export interface ApiError {
  message: string
  status: number
  details?: Record<string, string[]>
}

// Table Types
export interface TableColumn<T = any> {
  key: keyof T
  label: string
  sortable?: boolean
  render?: (value: any, row: T) => React.ReactNode
  width?: string | number
  align?: 'left' | 'center' | 'right'
}

export interface TableProps<T = any> {
  data: T[]
  columns: TableColumn<T>[]
  loading?: boolean
  pagination?: {
    page: number
    pageSize: number
    total: number
    onPageChange: (page: number) => void
    onPageSizeChange: (pageSize: number) => void
  }
  sorting?: {
    sortBy: keyof T
    sortOrder: 'asc' | 'desc'
    onSort: (key: keyof T) => void
  }
  selection?: {
    selectedRows: T[]
    onSelectionChange: (rows: T[]) => void
  }
  onRowClick?: (row: T) => void
}

// Chart Types
export interface ChartData {
  name: string
  value: number
  color?: string
}

export interface ChartConfig {
  type: 'bar' | 'line' | 'pie' | 'area' | 'scatter'
  data: ChartData[]
  xAxisKey?: string
  yAxisKey?: string
  colors?: string[]
  height?: number
  showLegend?: boolean
  showTooltip?: boolean
}
