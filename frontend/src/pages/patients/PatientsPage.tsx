import { useState } from 'react'
import { Plus, Search, Filter } from 'lucide-react'

const PatientsPage = () => {
  const [searchQuery, setSearchQuery] = useState('')

  const mockPatients = [
    {
      id: 1,
      patient_id: 'PAT001',
      full_name: 'John Doe',
      age: 35,
      phone_number: '+1234567890',
      email: 'john.doe@email.com',
      assigned_admin_name: 'Dr. Smith',
      is_active: true,
      created_at: '2024-01-15T10:30:00Z'
    },
    {
      id: 2,
      patient_id: 'PAT002',
      full_name: 'Jane Smith',
      age: 28,
      phone_number: '+1234567891',
      email: 'jane.smith@email.com',
      assigned_admin_name: 'Dr. Johnson',
      is_active: true,
      created_at: '2024-01-14T14:20:00Z'
    },
    {
      id: 3,
      patient_id: 'PAT003',
      full_name: 'Bob Wilson',
      age: 42,
      phone_number: '+1234567892',
      email: 'bob.wilson@email.com',
      assigned_admin_name: 'Dr. Brown',
      is_active: true,
      created_at: '2024-01-13T09:15:00Z'
    }
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Patients</h1>
          <p className="text-gray-600 dark:text-gray-400">Manage patient records and information</p>
        </div>
        <button className="btn btn-primary btn-md">
          <Plus className="w-4 h-4 mr-2" />
          Add Patient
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
                  placeholder="Search patients..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="input pl-10"
                />
              </div>
            </div>
            <button className="btn btn-outline btn-md">
              <Filter className="w-4 h-4 mr-2" />
              Filters
            </button>
          </div>
        </div>
      </div>

      {/* Patients Table */}
      <div className="card">
        <div className="card-content p-0">
          <div className="overflow-x-auto">
            <table className="table">
              <thead className="table-header">
                <tr className="table-row">
                  <th className="table-head">Patient ID</th>
                  <th className="table-head">Name</th>
                  <th className="table-head">Age</th>
                  <th className="table-head">Contact</th>
                  <th className="table-head">Assigned Admin</th>
                  <th className="table-head">Status</th>
                  <th className="table-head">Actions</th>
                </tr>
              </thead>
              <tbody className="table-body">
                {mockPatients.map((patient) => (
                  <tr key={patient.id} className="table-row">
                    <td className="table-cell font-medium">{patient.patient_id}</td>
                    <td className="table-cell">
                      <div>
                        <div className="font-medium text-gray-900 dark:text-white">
                          {patient.full_name}
                        </div>
                        <div className="text-sm text-gray-500 dark:text-gray-400">
                          {patient.email}
                        </div>
                      </div>
                    </td>
                    <td className="table-cell">{patient.age}</td>
                    <td className="table-cell">{patient.phone_number}</td>
                    <td className="table-cell">{patient.assigned_admin_name}</td>
                    <td className="table-cell">
                      <span className={`badge ${patient.is_active ? 'badge-success' : 'badge-secondary'}`}>
                        {patient.is_active ? 'Active' : 'Inactive'}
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

export default PatientsPage