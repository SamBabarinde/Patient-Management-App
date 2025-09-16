import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import type { User, LoginForm } from '@/types'

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
  permissions: Record<string, boolean>
}

const initialState: AuthState = {
  user: null,
  token: localStorage.getItem('token'),
  isAuthenticated: false,
  isLoading: false,
  error: null,
  permissions: {},
}

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    loginStart: (state) => {
      state.isLoading = true
      state.error = null
    },
    loginSuccess: (state, action: PayloadAction<{ user: User; token: string }>) => {
      state.isLoading = false
      state.isAuthenticated = true
      state.user = action.payload.user
      state.token = action.payload.token
      state.permissions = action.payload.user.permission_summary
      state.error = null
      
      // Store token in localStorage
      localStorage.setItem('token', action.payload.token)
    },
    loginFailure: (state, action: PayloadAction<string>) => {
      state.isLoading = false
      state.isAuthenticated = false
      state.user = null
      state.token = null
      state.permissions = {}
      state.error = action.payload
      
      // Remove token from localStorage
      localStorage.removeItem('token')
    },
    logout: (state) => {
      state.isAuthenticated = false
      state.user = null
      state.token = null
      state.permissions = {}
      state.error = null
      
      // Remove token from localStorage
      localStorage.removeItem('token')
    },
    updateUser: (state, action: PayloadAction<Partial<User>>) => {
      if (state.user) {
        state.user = { ...state.user, ...action.payload }
        state.permissions = state.user.permission_summary
      }
    },
    clearError: (state) => {
      state.error = null
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.isLoading = action.payload
    },
    // Check if user has specific permission
    hasPermission: (state, action: PayloadAction<string>) => {
      return state.permissions[action.payload] || false
    },
  },
})

export const {
  loginStart,
  loginSuccess,
  loginFailure,
  logout,
  updateUser,
  clearError,
  setLoading,
  hasPermission,
} = authSlice.actions

// Selectors
export const selectAuth = (state: { auth: AuthState }) => state.auth
export const selectUser = (state: { auth: AuthState }) => state.auth.user
export const selectIsAuthenticated = (state: { auth: AuthState }) => state.auth.isAuthenticated
export const selectIsLoading = (state: { auth: AuthState }) => state.auth.isLoading
export const selectError = (state: { auth: AuthState }) => state.auth.error
export const selectPermissions = (state: { auth: AuthState }) => state.auth.permissions
export const selectUserRole = (state: { auth: AuthState }) => state.auth.user?.role
export const selectIsManager = (state: { auth: AuthState }) => state.auth.user?.role === 'manager'
export const selectIsAdmin = (state: { auth: AuthState }) => state.auth.user?.role === 'admin'

// Permission selectors
export const selectCanManageUsers = (state: { auth: AuthState }) => 
  state.auth.permissions.can_manage_users || state.auth.user?.role === 'manager'
export const selectCanViewAllPatients = (state: { auth: AuthState }) => 
  state.auth.permissions.can_view_all_patients || state.auth.user?.role === 'manager'
export const selectCanManagePatients = (state: { auth: AuthState }) => 
  state.auth.permissions.can_manage_patients || state.auth.user?.role === 'manager'
export const selectCanSendReminders = (state: { auth: AuthState }) => 
  state.auth.permissions.can_send_reminders || state.auth.user?.role === 'manager'
export const selectCanManageAppointments = (state: { auth: AuthState }) => 
  state.auth.permissions.can_manage_appointments || state.auth.user?.role === 'manager'
export const selectCanManageMedications = (state: { auth: AuthState }) => 
  state.auth.permissions.can_manage_medications || state.auth.user?.role === 'manager'
export const selectCanViewReports = (state: { auth: AuthState }) => 
  state.auth.permissions.can_view_reports || state.auth.user?.role === 'manager'
export const selectCanManageHospitalSettings = (state: { auth: AuthState }) => 
  state.auth.permissions.can_manage_hospital_settings || state.auth.user?.role === 'manager'

export default authSlice.reducer
