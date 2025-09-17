import { Outlet } from 'react-router-dom'
import { useAppSelector } from '@/store/hooks'
import { selectSidebarOpen } from '@/store/slices/uiSlice'
import Sidebar from './Sidebar'
import Header from './Header'

const Layout = () => {
  const sidebarOpen = useAppSelector(selectSidebarOpen)

  return (
    <div className="flex h-screen bg-gray-50 dark:bg-gray-900">
      <Sidebar />
      <div className={`flex-1 flex flex-col overflow-hidden transition-all duration-300 ${
        sidebarOpen ? 'ml-64' : 'ml-16'
      }`}>
        <Header />
        <main className="flex-1 overflow-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

export default Layout