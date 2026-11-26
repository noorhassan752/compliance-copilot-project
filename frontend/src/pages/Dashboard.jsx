import { useAuth } from '../context/AuthContext'
import AdminDashboard from './admin/AdminDashboard'
import EmployerDashboard from './employer/EmployerDashboard'
import Readiness from './refugee/Readiness'

export default function Dashboard() {
  const { user } = useAuth()
  if (user.role === 'admin') return <AdminDashboard />
  if (user.role === 'refugee') return <Readiness />
  return <EmployerDashboard />
}
