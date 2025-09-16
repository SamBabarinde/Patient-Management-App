import { useEffect } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAppDispatch, useAppSelector } from '@/store/hooks'
import { selectIsAuthenticated, selectUser } from '@/store/slices/authSlice'
import { selectTheme } from '@/store/slices/uiSlice'

// Layout Components
import Layout from '@/components/layout/Layout'
import AuthLayout from '@/components/layout/AuthLayout'

// Auth Pages
import LoginPage from '@/pages/auth/LoginPage'

// Main Pages
import DashboardPage from '@/pages/DashboardPage'
import PatientsPage from '@/pages/patients/PatientsPage'
import PatientDetailPage from '@/pages/patients/PatientDetailPage'
import AppointmentsPage from '@/pages/appointments/AppointmentsPage'
import AppointmentDetailPage from '@/pages/appointments/AppointmentDetailPage'
import MedicationsPage from '@/pages/medications/MedicationsPage'
import MedicationDetailPage from '@/pages/medications/MedicationDetailPage'
import UsersPage from '@/pages/users/UsersPage'
import SettingsPage from '@/pages/SettingsPage'

// Protected Route Component
import ProtectedRoute from '@/components/auth/ProtectedRoute'

// Error Pages
import NotFoundPage from '@/pages/NotFoundPage'

function App() {
  const dispatch = useAppDispatch()
  const isAuthenticated = useAppSelector(selectIsAuthenticated)
  const user = useAppSelector(selectUser)
  const theme = useAppSelector(selectTheme)

  // Apply theme to document
  useEffect(() => {
    document.documentElement.classList.toggle('dark', theme === 'dark')
  }, [theme])

  // Check for existing token on app load
  useEffect(() => {
    const token = localStorage.getItem('token')
    if (token && !isAuthenticated) {
      // TODO: Validate token with API
      // dispatch(validateToken())
    }
  }, [dispatch, isAuthenticated])

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <Routes>
        {/* Public Routes */}
        <Route path="/login" element={
          isAuthenticated ? <Navigate to="/dashboard" replace /> : (
            <AuthLayout>
              <LoginPage />
            </AuthLayout>
          )
        } />

        {/* Protected Routes */}
        <Route path="/" element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />
          
          {/* Patient Routes */}
          <Route path="patients" element={<PatientsPage />} />
          <Route path="patients/:id" element={<PatientDetailPage />} />
          
          {/* Appointment Routes */}
          <Route path="appointments" element={<AppointmentsPage />} />
          <Route path="appointments/:id" element={<AppointmentDetailPage />} />
          
          {/* Medication Routes */}
          <Route path="medications" element={<MedicationsPage />} />
          <Route path="medications/:id" element={<MedicationDetailPage />} />
          
          {/* User Management Routes (Manager only) */}
          {user?.role === 'manager' && (
            <>
              <Route path="users" element={<UsersPage />} />
            </>
          )}
          
          {/* Settings */}
          <Route path="settings" element={<SettingsPage />} />
        </Route>

        {/* Catch all route */}
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </div>
  )
}

export default App
