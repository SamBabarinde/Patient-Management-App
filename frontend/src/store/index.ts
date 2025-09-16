import { configureStore } from '@reduxjs/toolkit'
import { setupListeners } from '@reduxjs/toolkit/query'
import { api } from './api'
import authSlice from './slices/authSlice'
import uiSlice from './slices/uiSlice'
import patientSlice from './slices/patientSlice'
import appointmentSlice from './slices/appointmentSlice'
import medicationSlice from './slices/medicationSlice'

export const store = configureStore({
  reducer: {
    [api.reducerPath]: api.reducer,
    auth: authSlice,
    ui: uiSlice,
    patients: patientSlice,
    appointments: appointmentSlice,
    medications: medicationSlice,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: [api.util.resetApiState.type],
      },
    }).concat(api.middleware),
  devTools: process.env.NODE_ENV !== 'production',
})

// Setup listeners for RTK Query
setupListeners(store.dispatch)

export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch

// Export hooks for use throughout the app
export { useAppDispatch, useAppSelector } from './hooks'
