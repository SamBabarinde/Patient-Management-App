import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import type { Appointment, AppointmentNote, AppointmentStats } from '@/types'

interface AppointmentState {
  appointments: Appointment[]
  selectedAppointment: Appointment | null
  notes: AppointmentNote[]
  stats: AppointmentStats | null
  timeline: {
    overdue: Appointment[]
    today: Appointment[]
    thisWeek: Appointment[]
    upcoming: Appointment[]
    past: Appointment[]
  }
  loading: boolean
  error: string | null
  searchQuery: string
  filters: {
    status?: string
    appointment_type?: string
    patient?: number
    doctor_name?: string
    payment_status?: string
  }
  sortBy: string
  sortOrder: 'asc' | 'desc'
  pagination: {
    page: number
    pageSize: number
    total: number
  }
}

const initialState: AppointmentState = {
  appointments: [],
  selectedAppointment: null,
  notes: [],
  stats: null,
  timeline: {
    overdue: [],
    today: [],
    thisWeek: [],
    upcoming: [],
    past: [],
  },
  loading: false,
  error: null,
  searchQuery: '',
  filters: {},
  sortBy: 'scheduled_datetime',
  sortOrder: 'asc',
  pagination: {
    page: 1,
    pageSize: 20,
    total: 0,
  },
}

const appointmentSlice = createSlice({
  name: 'appointments',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload
    },
    setAppointments: (state, action: PayloadAction<Appointment[]>) => {
      state.appointments = action.payload
    },
    addAppointment: (state, action: PayloadAction<Appointment>) => {
      state.appointments.unshift(action.payload)
    },
    updateAppointment: (state, action: PayloadAction<Appointment>) => {
      const index = state.appointments.findIndex(a => a.id === action.payload.id)
      if (index !== -1) {
        state.appointments[index] = action.payload
      }
      if (state.selectedAppointment?.id === action.payload.id) {
        state.selectedAppointment = action.payload
      }
    },
    removeAppointment: (state, action: PayloadAction<number>) => {
      state.appointments = state.appointments.filter(a => a.id !== action.payload)
      if (state.selectedAppointment?.id === action.payload) {
        state.selectedAppointment = null
      }
    },
    setSelectedAppointment: (state, action: PayloadAction<Appointment | null>) => {
      state.selectedAppointment = action.payload
    },
    setNotes: (state, action: PayloadAction<AppointmentNote[]>) => {
      state.notes = action.payload
    },
    addNote: (state, action: PayloadAction<AppointmentNote>) => {
      state.notes.unshift(action.payload)
    },
    updateNote: (state, action: PayloadAction<AppointmentNote>) => {
      const index = state.notes.findIndex(n => n.id === action.payload.id)
      if (index !== -1) {
        state.notes[index] = action.payload
      }
    },
    removeNote: (state, action: PayloadAction<number>) => {
      state.notes = state.notes.filter(n => n.id !== action.payload)
    },
    setStats: (state, action: PayloadAction<AppointmentStats>) => {
      state.stats = action.payload
    },
    setTimeline: (state, action: PayloadAction<AppointmentState['timeline']>) => {
      state.timeline = action.payload
    },
    setSearchQuery: (state, action: PayloadAction<string>) => {
      state.searchQuery = action.payload
    },
    setFilters: (state, action: PayloadAction<Partial<AppointmentState['filters']>>) => {
      state.filters = { ...state.filters, ...action.payload }
    },
    clearFilters: (state) => {
      state.filters = {}
    },
    setSorting: (state, action: PayloadAction<{ sortBy: string; sortOrder: 'asc' | 'desc' }>) => {
      state.sortBy = action.payload.sortBy
      state.sortOrder = action.payload.sortOrder
    },
    setPagination: (state, action: PayloadAction<Partial<AppointmentState['pagination']>>) => {
      state.pagination = { ...state.pagination, ...action.payload }
    },
    updateAppointmentStatus: (state, action: PayloadAction<{ id: number; status: string; timestamp?: string }>) => {
      const { id, status, timestamp } = action.payload
      const appointment = state.appointments.find(a => a.id === id)
      if (appointment) {
        appointment.status = status as any
        if (timestamp) {
          switch (status) {
            case 'confirmed':
              appointment.confirmed_at = timestamp
              break
            case 'completed':
              appointment.completed_at = timestamp
              break
            case 'cancelled':
              appointment.cancelled_at = timestamp
              break
          }
        }
      }
      if (state.selectedAppointment?.id === id) {
        state.selectedAppointment = appointment || state.selectedAppointment
      }
    },
    resetAppointmentState: (state) => {
      return { ...initialState }
    },
  },
})

export const {
  setLoading,
  setError,
  setAppointments,
  addAppointment,
  updateAppointment,
  removeAppointment,
  setSelectedAppointment,
  setNotes,
  addNote,
  updateNote,
  removeNote,
  setStats,
  setTimeline,
  setSearchQuery,
  setFilters,
  clearFilters,
  setSorting,
  setPagination,
  updateAppointmentStatus,
  resetAppointmentState,
} = appointmentSlice.actions

// Selectors
export const selectAppointments = (state: { appointments: AppointmentState }) => state.appointments.appointments
export const selectSelectedAppointment = (state: { appointments: AppointmentState }) => state.appointments.selectedAppointment
export const selectNotes = (state: { appointments: AppointmentState }) => state.appointments.notes
export const selectStats = (state: { appointments: AppointmentState }) => state.appointments.stats
export const selectTimeline = (state: { appointments: AppointmentState }) => state.appointments.timeline
export const selectLoading = (state: { appointments: AppointmentState }) => state.appointments.loading
export const selectError = (state: { appointments: AppointmentState }) => state.appointments.error
export const selectSearchQuery = (state: { appointments: AppointmentState }) => state.appointments.searchQuery
export const selectFilters = (state: { appointments: AppointmentState }) => state.appointments.filters
export const selectSorting = (state: { appointments: AppointmentState }) => ({
  sortBy: state.appointments.sortBy,
  sortOrder: state.appointments.sortOrder,
})
export const selectPagination = (state: { appointments: AppointmentState }) => state.appointments.pagination

// Computed selectors
export const selectFilteredAppointments = (state: { appointments: AppointmentState }) => {
  const { appointments, searchQuery, filters } = state.appointments
  
  let filtered = appointments
  
  // Apply search query
  if (searchQuery) {
    const query = searchQuery.toLowerCase()
    filtered = filtered.filter(appointment =>
      appointment.patient_info.first_name.toLowerCase().includes(query) ||
      appointment.patient_info.last_name.toLowerCase().includes(query) ||
      appointment.doctor_name.toLowerCase().includes(query) ||
      appointment.room_number?.toLowerCase().includes(query)
    )
  }
  
  // Apply filters
  if (filters.status) {
    filtered = filtered.filter(appointment => appointment.status === filters.status)
  }
  if (filters.appointment_type) {
    filtered = filtered.filter(appointment => appointment.appointment_type === filters.appointment_type)
  }
  if (filters.patient) {
    filtered = filtered.filter(appointment => appointment.patient === filters.patient)
  }
  if (filters.doctor_name) {
    filtered = filtered.filter(appointment => 
      appointment.doctor_name.toLowerCase().includes(filters.doctor_name!.toLowerCase())
    )
  }
  if (filters.payment_status) {
    filtered = filtered.filter(appointment => appointment.payment_status === filters.payment_status)
  }
  
  return filtered
}

export default appointmentSlice.reducer
