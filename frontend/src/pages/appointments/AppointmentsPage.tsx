import { useState } from 'react'
import { Plus, Calendar, Search, Filter } from 'lucide-react'

const AppointmentsPage = () => {
  const [searchQuery, setSearchQuery] = useState('')

  const mockAppointments = [
    {
      id: 1,
      patient_info: { first_name: 'John', last_name: 'Doe' },
      doctor_name: 'Dr. Smith',
      appointment_type: 'consultation',
      scheduled_datetime: '2024-01-20T10:00:00Z',
      status: 'scheduled',
      duration: 30
    },
    {
      id: 2,
      patient_info: { first_name: 'Jane', last_name: 'Smith' },
      doctor_name: 'Dr. Johnson',
      appointment_type: 'follow_up',
      scheduled_datetime: '2024-01-20T14:00:00Z',
      status: 'confirmed',
      duration: 45
    }
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Appointments</h1>
          <p className="text-gray-600 dark:text-gray-400">Manage patient appointments and scheduling</p>
        </div>
        <button className="btn btn-primary btn-md">
          <Plus className="w-4 h-4 mr-2" />
          New Appointment
        </button>
      </div>

      {/* Search and Filters */}
      <div className="card">
        <div className="card-content">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
                <input
                  type="text"
                  placeholder="Search appointments..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="input pl-10"
                />
              </div>
            </div>
            <button className="btn btn-outline btn-md">
              <Calendar className="w-4 h-4 mr-2" />
              Calendar View
            </button>
            <button className="btn btn-outline btn-md">
              <Filter className="w-4 h-4 mr-2" />
              Filters
            </button>
          </div>
        </div>
      </div>

      {/* Appointments Table */}
      <div className="card">
        <div className="card-content p-0">
          <div className="overflow-x-auto">
            <table className="table">
              <thead className="table-header">
                <tr className="table-row">
                  <th className="table-head">Patient</th>
                  <th className="table-head">Doctor</th>
                  <th className="table-head">Type</th>
                  <th className="table-head">Date & Time</th>
                  <th className="table-head">Duration</th>
                  <th className="table-head">Status</th>
                  <th className="table-head">Actions</th>
                </tr>
              </thead>
              <tbody className="table-body">
                {mockAppointments.map((appointment) => (
                  <tr key={appointment.id} className="table-row">
                    <td className="table-cell">
                      <div className="font-medium text-gray-900 dark:text-white">
                        {appointment.patient_info.first_name} {appointment.patient_info.last_name}
                      </div>
                    </td>
                    <td className="table-cell">{appointment.doctor_name}</td>
                    <td className="table-cell capitalize">{appointment.appointment_type}</td>
                    <td className="table-cell">
                      {new Date(appointment.scheduled_datetime).toLocaleString()}
                    </td>
                    <td className="table-cell">{appointment.duration} min</td>
                    <td className="table-cell">
                      <span className={`badge ${
                        appointment.status === 'confirmed' ? 'badge-success' : 
                        appointment.status === 'scheduled' ? 'badge-default' : 'badge-secondary'
                      }`}>
                        {appointment.status}
                      </span>
                    </td>
                    <td className="table-cell">
                      <div className="flex space-x-2">
                        <button className="btn btn-sm btn-outline">View</button>
                        <button className="btn btn-sm btn-outline">Edit</button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}

export default AppointmentsPage