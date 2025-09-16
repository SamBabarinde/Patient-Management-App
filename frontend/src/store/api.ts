import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react'
import type { RootState } from './index'

// Define the base query with authentication
const baseQuery = fetchBaseQuery({
  baseUrl: '/api',
  prepareHeaders: (headers, { getState }) => {
    // Get the token from the auth state
    const token = (getState() as RootState).auth.token
    
    if (token) {
      headers.set('authorization', `Bearer ${token}`)
    }
    
    headers.set('Content-Type', 'application/json')
    return headers
  },
})

// Create the API slice
export const api = createApi({
  reducerPath: 'api',
  baseQuery,
  tagTypes: [
    'User',
    'UserSession',
    'UserActivity',
    'Patient',
    'PatientDocument',
    'Appointment',
    'AppointmentNote',
    'Medication',
    'MedicationInteraction',
    'Stats',
  ],
  endpoints: () => ({}),
})

// Export hooks for usage in functional components
export const {
  usePrefetch,
  useLazyQuery,
} = api
