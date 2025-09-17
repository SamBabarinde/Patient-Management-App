import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAppDispatch, useAppSelector } from '@/store/hooks'
import { loginStart, loginSuccess, loginFailure, selectIsLoading, selectError } from '@/store/slices/authSlice'
import { Eye, EyeOff, Lock, User } from 'lucide-react'

const LoginPage = () => {
  const dispatch = useAppDispatch()
  const navigate = useNavigate()
  const isLoading = useAppSelector(selectIsLoading)
  const error = useAppSelector(selectError)

  const [formData, setFormData] = useState({
    username: '',
    password: ''
  })
  const [showPassword, setShowPassword] = useState(false)

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    })
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    dispatch(loginStart())

    try {
      // Mock login for now - replace with actual API call
      const mockUser = {
        id: 1,
        username: formData.username,
        email: 'user@example.com',
        first_name: 'John',
        last_name: 'Doe',
        full_name: 'John Doe',
        display_name: 'John Doe',
        role: formData.username === 'manager' ? 'manager' : 'admin' as 'manager' | 'admin',
        department: 'administration',
        employee_id: 'EMP001',
        phone_number: '+1234567890',
        profile_picture: '',
        permissions: {},
        permission_summary: {
          can_manage_users: formData.username === 'manager',
          can_view_all_patients: true,
          can_manage_patients: true,
          can_send_reminders: true,
          can_manage_appointments: true,
          can_manage_medications: true,
          can_view_reports: true,
          can_manage_hospital_settings: formData.username === 'manager',
        },
        is_active: true,
        is_online: true,
        created_by: null,
        created_by_name: null,
        last_login: new Date().toISOString(),
        last_login_ip: '127.0.0.1',
        last_activity: new Date().toISOString(),
        role_display_with_department: `${formData.username === 'manager' ? 'Manager' : 'Admin'} - Administration`,
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }

      const mockToken = 'mock-jwt-token'

      dispatch(loginSuccess({ user: mockUser, token: mockToken }))
      navigate('/dashboard')
    } catch (err) {
      dispatch(loginFailure('Invalid credentials'))
    }
  }

  return (
    <div className="w-full max-w-md">
      <div className="bg-white dark:bg-gray-800 shadow-lg rounded-lg px-8 py-10">
        <div className="text-center mb-8">
          <div className="mx-auto w-16 h-16 bg-primary-600 rounded-full flex items-center justify-center mb-4">
            <span className="text-white font-bold text-xl">HMS</span>
          </div>
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
            Hospital Management System
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mt-2">
            Sign in to your account
          </p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-100 border border-red-400 text-red-700 rounded">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label htmlFor="username" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Username
            </label>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <User className="h-5 w-5 text-gray-400" />
              </div>
              <input
                id="username"
                name="username"
                type="text"
                required
                value={formData.username}
                onChange={handleChange}
                className="input pl-10"
                placeholder="Enter your username"
              />
            </div>
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Password
            </label>
            <div className="relative">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <Lock className="h-5 w-5 text-gray-400" />
              </div>
              <input
                id="password"
                name="password"
                type={showPassword ? 'text' : 'password'}
                required
                value={formData.password}
                onChange={handleChange}
                className="input pl-10 pr-10"
                placeholder="Enter your password"
              />
              <button
                type="button"
                className="absolute inset-y-0 right-0 pr-3 flex items-center"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? (
                  <EyeOff className="h-5 w-5 text-gray-400" />
                ) : (
                  <Eye className="h-5 w-5 text-gray-400" />
                )}
              </button>
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="btn btn-primary btn-md w-full"
          >
            {isLoading ? 'Signing in...' : 'Sign in'}
          </button>
        </form>

        <div className="mt-6 text-center">
          <p className="text-sm text-gray-600 dark:text-gray-400">
            Demo credentials:
          </p>
          <p className="text-xs text-gray-500 dark:text-gray-500 mt-1">
            Manager: manager/manager123 | Admin: admin1/admin123
          </p>
        </div>
      </div>
    </div>
  )
}

export default LoginPage