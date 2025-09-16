import { z } from 'zod'
import { VALIDATION_RULES } from './constants'

// Common validation schemas
export const emailSchema = z
  .string()
  .min(1, 'Email is required')
  .email('Invalid email format')

export const passwordSchema = z
  .string()
  .min(VALIDATION_RULES.PASSWORD_MIN_LENGTH, `Password must be at least ${VALIDATION_RULES.PASSWORD_MIN_LENGTH} characters`)
  .regex(/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/, 'Password must contain at least one uppercase letter, one lowercase letter, and one number')

export const usernameSchema = z
  .string()
  .min(VALIDATION_RULES.USERNAME_MIN_LENGTH, `Username must be at least ${VALIDATION_RULES.USERNAME_MIN_LENGTH} characters`)
  .max(VALIDATION_RULES.USERNAME_MAX_LENGTH, `Username must be no more than ${VALIDATION_RULES.USERNAME_MAX_LENGTH} characters`)
  .regex(/^[a-zA-Z0-9_]+$/, 'Username can only contain letters, numbers, and underscores')

export const phoneSchema = z
  .string()
  .min(VALIDATION_RULES.PHONE_MIN_LENGTH, `Phone number must be at least ${VALIDATION_RULES.PHONE_MIN_LENGTH} digits`)
  .max(VALIDATION_RULES.PHONE_MAX_LENGTH, `Phone number must be no more than ${VALIDATION_RULES.PHONE_MAX_LENGTH} digits`)
  .regex(/^[\+]?[1-9][\d]{0,15}$/, 'Invalid phone number format')

export const nameSchema = z
  .string()
  .min(VALIDATION_RULES.NAME_MIN_LENGTH, `Name must be at least ${VALIDATION_RULES.NAME_MIN_LENGTH} characters`)
  .max(VALIDATION_RULES.NAME_MAX_LENGTH, `Name must be no more than ${VALIDATION_RULES.NAME_MAX_LENGTH} characters`)
  .regex(/^[a-zA-Z\s'-]+$/, 'Name can only contain letters, spaces, hyphens, and apostrophes')

export const requiredStringSchema = z
  .string()
  .min(1, 'This field is required')

export const optionalStringSchema = z
  .string()
  .optional()

export const descriptionSchema = z
  .string()
  .max(VALIDATION_RULES.DESCRIPTION_MAX_LENGTH, `Description must be no more than ${VALIDATION_RULES.DESCRIPTION_MAX_LENGTH} characters`)
  .optional()

export const notesSchema = z
  .string()
  .max(VALIDATION_RULES.NOTES_MAX_LENGTH, `Notes must be no more than ${VALIDATION_RULES.NOTES_MAX_LENGTH} characters`)
  .optional()

// Auth validation schemas
export const loginSchema = z.object({
  username: requiredStringSchema,
  password: requiredStringSchema,
})

export const userCreateSchema = z.object({
  username: usernameSchema,
  email: emailSchema,
  first_name: nameSchema,
  last_name: nameSchema,
  role: z.enum(['manager', 'admin']),
  department: z.string().min(1, 'Department is required'),
  employee_id: z.string().optional(),
  phone_number: phoneSchema.optional(),
  permissions: z.record(z.boolean()).optional(),
  password: passwordSchema,
  password_confirm: z.string(),
}).refine((data) => data.password === data.password_confirm, {
  message: "Passwords don't match",
  path: ["password_confirm"],
})

export const userUpdateSchema = z.object({
  email: emailSchema.optional(),
  first_name: nameSchema.optional(),
  last_name: nameSchema.optional(),
  phone_number: phoneSchema.optional(),
  profile_picture: z.string().optional(),
  permissions: z.record(z.boolean()).optional(),
  is_active: z.boolean().optional(),
})

// Patient validation schemas
export const patientCreateSchema = z.object({
  first_name: nameSchema,
  last_name: nameSchema,
  date_of_birth: z.string().min(1, 'Date of birth is required'),
  gender: z.enum(['male', 'female', 'other']),
  phone_number: phoneSchema.optional(),
  email: emailSchema.optional(),
  address: requiredStringSchema,
  emergency_contact: nameSchema,
  emergency_phone: phoneSchema,
  blood_type: z.enum(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']).optional(),
  height: z.number().min(0).max(300).optional(),
  weight: z.number().min(0).max(1000).optional(),
  allergies: notesSchema,
  medical_conditions: notesSchema,
  medical_history: notesSchema,
  family_history: notesSchema,
  notes: notesSchema,
  current_medications: notesSchema,
  insurance_provider: optionalStringSchema,
  insurance_number: optionalStringSchema,
  assigned_admin: z.number().optional(),
  preferred_contact_method: z.enum(['phone', 'email', 'sms', 'whatsapp']).default('phone'),
  preferred_language: z.string().default('en'),
  reminder_preferences: z.record(z.any()).optional(),
})

export const patientUpdateSchema = patientCreateSchema.partial()

// Appointment validation schemas
export const appointmentCreateSchema = z.object({
  patient: z.number().min(1, 'Patient is required'),
  doctor_name: nameSchema,
  appointment_type: z.enum(['consultation', 'follow_up', 'checkup', 'emergency', 'surgery', 'other']),
  scheduled_datetime: z.string().min(1, 'Scheduled date and time is required'),
  duration: z.number().min(5).max(480).default(30), // 5 minutes to 8 hours
  notes: notesSchema,
  special_instructions: notesSchema,
  room_number: optionalStringSchema,
  cost: z.number().min(0).optional(),
  payment_status: z.enum(['pending', 'paid', 'partial', 'cancelled']).default('pending'),
})

export const appointmentUpdateSchema = appointmentCreateSchema.partial()

export const appointmentNoteSchema = z.object({
  note_type: z.enum(['general', 'symptom', 'diagnosis', 'treatment', 'prescription', 'follow_up', 'vital', 'other']),
  title: requiredStringSchema,
  content: requiredStringSchema,
  is_private: z.boolean().default(false),
})

// Medication validation schemas
export const medicationCreateSchema = z.object({
  patient: z.number().min(1, 'Patient is required'),
  drug_name: requiredStringSchema,
  generic_name: optionalStringSchema,
  dosage: requiredStringSchema,
  medication_type: z.enum(['tablet', 'capsule', 'liquid', 'injection', 'cream', 'ointment', 'drops', 'inhaler', 'patch', 'other']),
  frequency: z.enum(['once_daily', 'twice_daily', 'three_times_daily', 'four_times_daily', 'every_6_hours', 'every_8_hours', 'every_12_hours', 'weekly', 'monthly', 'as_needed']),
  quantity: z.number().min(1).max(1000),
  total_quantity: z.number().min(1).max(10000).optional(),
  start_date: z.string().min(1, 'Start date is required'),
  end_date: z.string().optional(),
  instructions: requiredStringSchema,
  side_effects: notesSchema,
  contraindications: notesSchema,
  prescribed_by: nameSchema,
  prescribed_by_user: z.number().optional(),
  is_active: z.boolean().default(true),
  reminder_time: z.string().min(1, 'Reminder time is required'),
  reminder_enabled: z.boolean().default(true),
  cost_per_unit: z.number().min(0).optional(),
  total_cost: z.number().min(0).optional(),
})

export const medicationUpdateSchema = medicationCreateSchema.partial()

export const medicationInteractionSchema = z.object({
  medication1: z.number().min(1, 'First medication is required'),
  medication2: z.number().min(1, 'Second medication is required'),
  severity: z.enum(['minor', 'moderate', 'major', 'severe']),
  description: requiredStringSchema,
  recommendation: notesSchema,
})

// Search validation schemas
export const searchSchema = z.object({
  query: z.string().min(1, 'Search query is required'),
  search_fields: z.array(z.string()).optional(),
  filters: z.record(z.any()).optional(),
  ordering: z.string().optional(),
  page: z.number().min(1).optional(),
  page_size: z.number().min(1).max(100).optional(),
})

// File upload validation schemas
export const fileUploadSchema = z.object({
  file: z.instanceof(File),
  title: requiredStringSchema,
  document_type: z.enum(['id', 'insurance', 'medical_report', 'lab_result', 'prescription', 'xray', 'mri', 'ct_scan', 'other']),
  description: notesSchema,
})

// Bulk action validation schemas
export const bulkActionSchema = z.object({
  action: z.enum(['confirm', 'cancel', 'complete', 'mark_no_show', 'send_reminder', 'activate', 'deactivate']),
  reason: z.string().optional(),
})

// Export all schemas
export const schemas = {
  // Common
  email: emailSchema,
  password: passwordSchema,
  username: usernameSchema,
  phone: phoneSchema,
  name: nameSchema,
  requiredString: requiredStringSchema,
  optionalString: optionalStringSchema,
  description: descriptionSchema,
  notes: notesSchema,
  
  // Auth
  login: loginSchema,
  userCreate: userCreateSchema,
  userUpdate: userUpdateSchema,
  
  // Patient
  patientCreate: patientCreateSchema,
  patientUpdate: patientUpdateSchema,
  
  // Appointment
  appointmentCreate: appointmentCreateSchema,
  appointmentUpdate: appointmentUpdateSchema,
  appointmentNote: appointmentNoteSchema,
  
  // Medication
  medicationCreate: medicationCreateSchema,
  medicationUpdate: medicationUpdateSchema,
  medicationInteraction: medicationInteractionSchema,
  
  // Search
  search: searchSchema,
  
  // File upload
  fileUpload: fileUploadSchema,
  
  // Bulk actions
  bulkAction: bulkActionSchema,
}

// Validation helper functions
export const validateForm = <T>(schema: z.ZodSchema<T>, data: unknown): { success: boolean; data?: T; errors?: Record<string, string> } => {
  try {
    const validatedData = schema.parse(data)
    return { success: true, data: validatedData }
  } catch (error) {
    if (error instanceof z.ZodError) {
      const errors: Record<string, string> = {}
      error.errors.forEach((err) => {
        const path = err.path.join('.')
        errors[path] = err.message
      })
      return { success: false, errors }
    }
    return { success: false, errors: { general: 'Validation failed' } }
  }
}

export const validateField = <T>(schema: z.ZodSchema<T>, value: unknown): { success: boolean; error?: string } => {
  try {
    schema.parse(value)
    return { success: true }
  } catch (error) {
    if (error instanceof z.ZodError) {
      return { success: false, error: error.errors[0]?.message }
    }
    return { success: false, error: 'Validation failed' }
  }
}
