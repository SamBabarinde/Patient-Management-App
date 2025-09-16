import { createSlice, PayloadAction } from '@reduxjs/toolkit'
import type { Notification } from '@/types'

interface UIState {
  theme: 'light' | 'dark'
  sidebarOpen: boolean
  loading: boolean
  notifications: Notification[]
  modals: {
    patientCreate: boolean
    patientEdit: boolean
    appointmentCreate: boolean
    appointmentEdit: boolean
    medicationCreate: boolean
    medicationEdit: boolean
    userCreate: boolean
    userEdit: boolean
    confirmDelete: boolean
  }
  selectedItems: {
    patients: number[]
    appointments: number[]
    medications: number[]
    users: number[]
  }
  searchQuery: string
  filters: Record<string, any>
  sortBy: string
  sortOrder: 'asc' | 'desc'
}

const initialState: UIState = {
  theme: (localStorage.getItem('theme') as 'light' | 'dark') || 'light',
  sidebarOpen: true,
  loading: false,
  notifications: [],
  modals: {
    patientCreate: false,
    patientEdit: false,
    appointmentCreate: false,
    appointmentEdit: false,
    medicationCreate: false,
    medicationEdit: false,
    userCreate: false,
    userEdit: false,
    confirmDelete: false,
  },
  selectedItems: {
    patients: [],
    appointments: [],
    medications: [],
    users: [],
  },
  searchQuery: '',
  filters: {},
  sortBy: '',
  sortOrder: 'asc',
}

const uiSlice = createSlice({
  name: 'ui',
  initialState,
  reducers: {
    setTheme: (state, action: PayloadAction<'light' | 'dark'>) => {
      state.theme = action.payload
      localStorage.setItem('theme', action.payload)
    },
    toggleTheme: (state) => {
      state.theme = state.theme === 'light' ? 'dark' : 'light'
      localStorage.setItem('theme', state.theme)
    },
    setSidebarOpen: (state, action: PayloadAction<boolean>) => {
      state.sidebarOpen = action.payload
    },
    toggleSidebar: (state) => {
      state.sidebarOpen = !state.sidebarOpen
    },
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload
    },
    addNotification: (state, action: PayloadAction<Omit<Notification, 'id' | 'timestamp' | 'read'>>) => {
      const notification: Notification = {
        ...action.payload,
        id: Date.now().toString(),
        timestamp: Date.now(),
        read: false,
      }
      state.notifications.unshift(notification)
      
      // Keep only last 50 notifications
      if (state.notifications.length > 50) {
        state.notifications = state.notifications.slice(0, 50)
      }
    },
    removeNotification: (state, action: PayloadAction<string>) => {
      state.notifications = state.notifications.filter(n => n.id !== action.payload)
    },
    markNotificationAsRead: (state, action: PayloadAction<string>) => {
      const notification = state.notifications.find(n => n.id === action.payload)
      if (notification) {
        notification.read = true
      }
    },
    markAllNotificationsAsRead: (state) => {
      state.notifications.forEach(notification => {
        notification.read = true
      })
    },
    clearNotifications: (state) => {
      state.notifications = []
    },
    openModal: (state, action: PayloadAction<keyof UIState['modals']>) => {
      state.modals[action.payload] = true
    },
    closeModal: (state, action: PayloadAction<keyof UIState['modals']>) => {
      state.modals[action.payload] = false
    },
    closeAllModals: (state) => {
      Object.keys(state.modals).forEach(key => {
        state.modals[key as keyof UIState['modals']] = false
      })
    },
    setSelectedItems: (state, action: PayloadAction<{ type: keyof UIState['selectedItems']; items: number[] }>) => {
      state.selectedItems[action.payload.type] = action.payload.items
    },
    addSelectedItem: (state, action: PayloadAction<{ type: keyof UIState['selectedItems']; item: number }>) => {
      const { type, item } = action.payload
      if (!state.selectedItems[type].includes(item)) {
        state.selectedItems[type].push(item)
      }
    },
    removeSelectedItem: (state, action: PayloadAction<{ type: keyof UIState['selectedItems']; item: number }>) => {
      const { type, item } = action.payload
      state.selectedItems[type] = state.selectedItems[type].filter(id => id !== item)
    },
    clearSelectedItems: (state, action: PayloadAction<keyof UIState['selectedItems']>) => {
      state.selectedItems[action.payload] = []
    },
    clearAllSelectedItems: (state) => {
      Object.keys(state.selectedItems).forEach(key => {
        state.selectedItems[key as keyof UIState['selectedItems']] = []
      })
    },
    setSearchQuery: (state, action: PayloadAction<string>) => {
      state.searchQuery = action.payload
    },
    setFilters: (state, action: PayloadAction<Record<string, any>>) => {
      state.filters = action.payload
    },
    updateFilter: (state, action: PayloadAction<{ key: string; value: any }>) => {
      state.filters[action.payload.key] = action.payload.value
    },
    removeFilter: (state, action: PayloadAction<string>) => {
      delete state.filters[action.payload]
    },
    clearFilters: (state) => {
      state.filters = {}
    },
    setSorting: (state, action: PayloadAction<{ sortBy: string; sortOrder: 'asc' | 'desc' }>) => {
      state.sortBy = action.payload.sortBy
      state.sortOrder = action.payload.sortOrder
    },
    toggleSort: (state, action: PayloadAction<string>) => {
      if (state.sortBy === action.payload) {
        state.sortOrder = state.sortOrder === 'asc' ? 'desc' : 'asc'
      } else {
        state.sortBy = action.payload
        state.sortOrder = 'asc'
      }
    },
    resetUI: (state) => {
      return { ...initialState, theme: state.theme }
    },
  },
})

export const {
  setTheme,
  toggleTheme,
  setSidebarOpen,
  toggleSidebar,
  setLoading,
  addNotification,
  removeNotification,
  markNotificationAsRead,
  markAllNotificationsAsRead,
  clearNotifications,
  openModal,
  closeModal,
  closeAllModals,
  setSelectedItems,
  addSelectedItem,
  removeSelectedItem,
  clearSelectedItems,
  clearAllSelectedItems,
  setSearchQuery,
  setFilters,
  updateFilter,
  removeFilter,
  clearFilters,
  setSorting,
  toggleSort,
  resetUI,
} = uiSlice.actions

// Selectors
export const selectTheme = (state: { ui: UIState }) => state.ui.theme
export const selectSidebarOpen = (state: { ui: UIState }) => state.ui.sidebarOpen
export const selectLoading = (state: { ui: UIState }) => state.ui.loading
export const selectNotifications = (state: { ui: UIState }) => state.ui.notifications
export const selectUnreadNotifications = (state: { ui: UIState }) => 
  state.ui.notifications.filter(n => !n.read)
export const selectModals = (state: { ui: UIState }) => state.ui.modals
export const selectSelectedItems = (state: { ui: UIState }) => state.ui.selectedItems
export const selectSearchQuery = (state: { ui: UIState }) => state.ui.searchQuery
export const selectFilters = (state: { ui: UIState }) => state.ui.filters
export const selectSorting = (state: { ui: UIState }) => ({
  sortBy: state.ui.sortBy,
  sortOrder: state.ui.sortOrder,
})

export default uiSlice.reducer
