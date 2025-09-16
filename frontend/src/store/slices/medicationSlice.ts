import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import type { Medication, MedicationInteraction, MedicationStats } from '@/types'

interface MedicationState {
  medications: Medication[]
  selectedMedication: Medication | null
  interactions: MedicationInteraction[]
  stats: MedicationStats | null
  loading: boolean
  error: string | null
  searchQuery: string
  filters: {
    frequency?: string
    is_active?: boolean
    patient?: number
    prescribed_by?: string
    medication_type?: string
  }
  sortBy: string
  sortOrder: 'asc' | 'desc'
  pagination: {
    page: number
    pageSize: number
    total: number
  }
}

const initialState: MedicationState = {
  medications: [],
  selectedMedication: null,
  interactions: [],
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

const medicationSlice = createSlice({
  name: 'medications',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload
    },
    setMedications: (state, action: PayloadAction<Medication[]>) => {
      state.medications = action.payload
    },
    addMedication: (state, action: PayloadAction<Medication>) => {
      state.medications.unshift(action.payload)
    },
    updateMedication: (state, action: PayloadAction<Medication>) => {
      const index = state.medications.findIndex(m => m.id === action.payload.id)
      if (index !== -1) {
        state.medications[index] = action.payload
      }
      if (state.selectedMedication?.id === action.payload.id) {
        state.selectedMedication = action.payload
      }
    },
    removeMedication: (state, action: PayloadAction<number>) => {
      state.medications = state.medications.filter(m => m.id !== action.payload)
      if (state.selectedMedication?.id === action.payload) {
        state.selectedMedication = null
      }
    },
    setSelectedMedication: (state, action: PayloadAction<Medication | null>) => {
      state.selectedMedication = action.payload
    },
    setInteractions: (state, action: PayloadAction<MedicationInteraction[]>) => {
      state.interactions = action.payload
    },
    addInteraction: (state, action: PayloadAction<MedicationInteraction>) => {
      state.interactions.unshift(action.payload)
    },
    updateInteraction: (state, action: PayloadAction<MedicationInteraction>) => {
      const index = state.interactions.findIndex(i => i.id === action.payload.id)
      if (index !== -1) {
        state.interactions[index] = action.payload
      }
    },
    removeInteraction: (state, action: PayloadAction<number>) => {
      state.interactions = state.interactions.filter(i => i.id !== action.payload)
    },
    setStats: (state, action: PayloadAction<MedicationStats>) => {
      state.stats = action.payload
    },
    setSearchQuery: (state, action: PayloadAction<string>) => {
      state.searchQuery = action.payload
    },
    setFilters: (state, action: PayloadAction<Partial<MedicationState['filters']>>) => {
      state.filters = { ...state.filters, ...action.payload }
    },
    clearFilters: (state) => {
      state.filters = {}
    },
    setSorting: (state, action: PayloadAction<{ sortBy: string; sortOrder: 'asc' | 'desc' }>) => {
      state.sortBy = action.payload.sortBy
      state.sortOrder = action.payload.sortOrder
    },
    setPagination: (state, action: PayloadAction<Partial<MedicationState['pagination']>>) => {
      state.pagination = { ...state.pagination, ...action.payload }
    },
    updateMedicationStatus: (state, action: PayloadAction<{ id: number; is_active: boolean }>) => {
      const { id, is_active } = action.payload
      const medication = state.medications.find(m => m.id === id)
      if (medication) {
        medication.is_active = is_active
      }
      if (state.selectedMedication?.id === id) {
        state.selectedMedication = medication || state.selectedMedication
      }
    },
    resetMedicationState: (state) => {
      return { ...initialState }
    },
  },
})

export const {
  setLoading,
  setError,
  setMedications,
  addMedication,
  updateMedication,
  removeMedication,
  setSelectedMedication,
  setInteractions,
  addInteraction,
  updateInteraction,
  removeInteraction,
  setStats,
  setSearchQuery,
  setFilters,
  clearFilters,
  setSorting,
  setPagination,
  updateMedicationStatus,
  resetMedicationState,
} = medicationSlice.actions

// Selectors
export const selectMedications = (state: { medications: MedicationState }) => state.medications.medications
export const selectSelectedMedication = (state: { medications: MedicationState }) => state.medications.selectedMedication
export const selectInteractions = (state: { medications: MedicationState }) => state.medications.interactions
export const selectStats = (state: { medications: MedicationState }) => state.medications.stats
export const selectLoading = (state: { medications: MedicationState }) => state.medications.loading
export const selectError = (state: { medications: MedicationState }) => state.medications.error
export const selectSearchQuery = (state: { medications: MedicationState }) => state.medications.searchQuery
export const selectFilters = (state: { medications: MedicationState }) => state.medications.filters
export const selectSorting = (state: { medications: MedicationState }) => ({
  sortBy: state.medications.sortBy,
  sortOrder: state.medications.sortOrder,
})
export const selectPagination = (state: { medications: MedicationState }) => state.medications.pagination

// Computed selectors
export const selectFilteredMedications = (state: { medications: MedicationState }) => {
  const { medications, searchQuery, filters } = state.medications
  
  let filtered = medications
  
  // Apply search query
  if (searchQuery) {
    const query = searchQuery.toLowerCase()
    filtered = filtered.filter(medication =>
      medication.drug_name.toLowerCase().includes(query) ||
      medication.generic_name?.toLowerCase().includes(query) ||
      medication.patient_info.first_name.toLowerCase().includes(query) ||
      medication.patient_info.last_name.toLowerCase().includes(query) ||
      medication.prescribed_by.toLowerCase().includes(query)
    )
  }
  
  // Apply filters
  if (filters.frequency) {
    filtered = filtered.filter(medication => medication.frequency === filters.frequency)
  }
  if (filters.is_active !== undefined) {
    filtered = filtered.filter(medication => medication.is_active === filters.is_active)
  }
  if (filters.patient) {
    filtered = filtered.filter(medication => medication.patient === filters.patient)
  }
  if (filters.prescribed_by) {
    filtered = filtered.filter(medication => 
      medication.prescribed_by.toLowerCase().includes(filters.prescribed_by!.toLowerCase())
    )
  }
  if (filters.medication_type) {
    filtered = filtered.filter(medication => medication.medication_type === filters.medication_type)
  }
  
  return filtered
}

export const selectActiveMedications = (state: { medications: MedicationState }) => {
  return state.medications.medications.filter(medication => medication.is_active)
}

export const selectExpiringMedications = (state: { medications: MedicationState }, days: number = 7) => {
  const today = new Date()
  const futureDate = new Date(today.getTime() + days * 24 * 60 * 60 * 1000)
  
  return state.medications.medications.filter(medication => {
    if (!medication.end_date || !medication.is_active) return false
    const endDate = new Date(medication.end_date)
    return endDate <= futureDate && endDate >= today
  })
}

export const selectDueForReminder = (state: { medications: MedicationState }) => {
  const now = new Date()
  const currentTime = now.getHours() * 60 + now.getMinutes()
  
  return state.medications.medications.filter(medication => {
    if (!medication.is_active || !medication.reminder_enabled) return false
    
    const reminderTime = medication.reminder_time.split(':')
    const reminderMinutes = parseInt(reminderTime[0]) * 60 + parseInt(reminderTime[1])
    
    // Check if it's time for reminder (within 30 minutes)
    const timeDiff = Math.abs(currentTime - reminderMinutes)
    return timeDiff <= 30
  })
}

export default medicationSlice.reducer
