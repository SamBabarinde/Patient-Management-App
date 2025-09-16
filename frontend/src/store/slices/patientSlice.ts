import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import type { Patient, PatientDocument, PatientStats } from '@/types'

interface PatientState {
  patients: Patient[]
  selectedPatient: Patient | null
  documents: PatientDocument[]
  stats: PatientStats | null
  loading: boolean
  error: string | null
  searchQuery: string
  filters: {
    gender?: string
    blood_type?: string
    is_active?: boolean
    assigned_admin?: number
    risk_level?: string
  }
  sortBy: string
  sortOrder: 'asc' | 'desc'
  pagination: {
    page: number
    pageSize: number
    total: number
  }
}

const initialState: PatientState = {
  patients: [],
  selectedPatient: null,
  documents: [],
  stats: null,
  loading: false,
  error: null,
  searchQuery: '',
  filters: {},
  sortBy: 'created_at',
  sortOrder: 'desc',
  pagination: {
    page: 1,
    pageSize: 20,
    total: 0,
  },
}

const patientSlice = createSlice({
  name: 'patients',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload
    },
    setPatients: (state, action: PayloadAction<Patient[]>) => {
      state.patients = action.payload
    },
    addPatient: (state, action: PayloadAction<Patient>) => {
      state.patients.unshift(action.payload)
    },
    updatePatient: (state, action: PayloadAction<Patient>) => {
      const index = state.patients.findIndex(p => p.id === action.payload.id)
      if (index !== -1) {
        state.patients[index] = action.payload
      }
      if (state.selectedPatient?.id === action.payload.id) {
        state.selectedPatient = action.payload
      }
    },
    removePatient: (state, action: PayloadAction<number>) => {
      state.patients = state.patients.filter(p => p.id !== action.payload)
      if (state.selectedPatient?.id === action.payload) {
        state.selectedPatient = null
      }
    },
    setSelectedPatient: (state, action: PayloadAction<Patient | null>) => {
      state.selectedPatient = action.payload
    },
    setDocuments: (state, action: PayloadAction<PatientDocument[]>) => {
      state.documents = action.payload
    },
    addDocument: (state, action: PayloadAction<PatientDocument>) => {
      state.documents.unshift(action.payload)
    },
    updateDocument: (state, action: PayloadAction<PatientDocument>) => {
      const index = state.documents.findIndex(d => d.id === action.payload.id)
      if (index !== -1) {
        state.documents[index] = action.payload
      }
    },
    removeDocument: (state, action: PayloadAction<number>) => {
      state.documents = state.documents.filter(d => d.id !== action.payload)
    },
    setStats: (state, action: PayloadAction<PatientStats>) => {
      state.stats = action.payload
    },
    setSearchQuery: (state, action: PayloadAction<string>) => {
      state.searchQuery = action.payload
    },
    setFilters: (state, action: PayloadAction<Partial<PatientState['filters']>>) => {
      state.filters = { ...state.filters, ...action.payload }
    },
    clearFilters: (state) => {
      state.filters = {}
    },
    setSorting: (state, action: PayloadAction<{ sortBy: string; sortOrder: 'asc' | 'desc' }>) => {
      state.sortBy = action.payload.sortBy
      state.sortOrder = action.payload.sortOrder
    },
    setPagination: (state, action: PayloadAction<Partial<PatientState['pagination']>>) => {
      state.pagination = { ...state.pagination, ...action.payload }
    },
    resetPatientState: (state) => {
      return { ...initialState }
    },
  },
})

export const {
  setLoading,
  setError,
  setPatients,
  addPatient,
  updatePatient,
  removePatient,
  setSelectedPatient,
  setDocuments,
  addDocument,
  updateDocument,
  removeDocument,
  setStats,
  setSearchQuery,
  setFilters,
  clearFilters,
  setSorting,
  setPagination,
  resetPatientState,
} = patientSlice.actions

// Selectors
export const selectPatients = (state: { patients: PatientState }) => state.patients.patients
export const selectSelectedPatient = (state: { patients: PatientState }) => state.patients.selectedPatient
export const selectDocuments = (state: { patients: PatientState }) => state.patients.documents
export const selectStats = (state: { patients: PatientState }) => state.patients.stats
export const selectLoading = (state: { patients: PatientState }) => state.patients.loading
export const selectError = (state: { patients: PatientState }) => state.patients.error
export const selectSearchQuery = (state: { patients: PatientState }) => state.patients.searchQuery
export const selectFilters = (state: { patients: PatientState }) => state.patients.filters
export const selectSorting = (state: { patients: PatientState }) => ({
  sortBy: state.patients.sortBy,
  sortOrder: state.patients.sortOrder,
})
export const selectPagination = (state: { patients: PatientState }) => state.patients.pagination

// Computed selectors
export const selectFilteredPatients = (state: { patients: PatientState }) => {
  const { patients, searchQuery, filters } = state.patients
  
  let filtered = patients
  
  // Apply search query
  if (searchQuery) {
    const query = searchQuery.toLowerCase()
    filtered = filtered.filter(patient =>
      patient.first_name.toLowerCase().includes(query) ||
      patient.last_name.toLowerCase().includes(query) ||
      patient.patient_id.toLowerCase().includes(query) ||
      patient.phone_number?.toLowerCase().includes(query) ||
      patient.email?.toLowerCase().includes(query)
    )
  }
  
  // Apply filters
  if (filters.gender) {
    filtered = filtered.filter(patient => patient.gender === filters.gender)
  }
  if (filters.blood_type) {
    filtered = filtered.filter(patient => patient.blood_type === filters.blood_type)
  }
  if (filters.is_active !== undefined) {
    filtered = filtered.filter(patient => patient.is_active === filters.is_active)
  }
  if (filters.assigned_admin) {
    filtered = filtered.filter(patient => patient.assigned_admin === filters.assigned_admin)
  }
  if (filters.risk_level) {
    filtered = filtered.filter(patient => patient.risk_level === filters.risk_level)
  }
  
  return filtered
}

export default patientSlice.reducer
