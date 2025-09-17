import { useParams } from 'react-router-dom'

const AppointmentDetailPage = () => {
  const { id } = useParams()

  return (
    <div className="space-y-6">
      <div className="card">
        <div className="card-content">
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
            Appointment Details - ID: {id}
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mt-2">
            This page will show detailed appointment information.
          </p>
        </div>
      </div>
    </div>
  )
}

export default AppointmentDetailPage