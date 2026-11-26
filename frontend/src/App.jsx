import { Route, Routes } from 'react-router-dom'
import { AppLayout, ProtectedRoute } from './components/Layout'
import Copilot from './pages/Copilot'
import Dashboard from './pages/Dashboard'
import Guide from './pages/Guide'
import Guides from './pages/Guides'
import Landing from './pages/Landing'
import Login from './pages/Login'
import NotFound from './pages/NotFound'
import Payroll from './pages/Payroll'
import Register from './pages/Register'
import SharedReadiness from './pages/SharedReadiness'
import Articles from './pages/admin/Articles'
import CaseDetail from './pages/employer/CaseDetail'
import NewCase from './pages/employer/NewCase'

export default function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        {/* Public */}
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/guides" element={<Guides />} />
        <Route path="/guides/:slug" element={<Guide />} />
        <Route path="/payroll" element={<Payroll />} />
        <Route path="/r/:slug" element={<SharedReadiness />} />

        {/* Any logged-in user */}
        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/copilot" element={<Copilot />} />
        </Route>

        {/* Employers (and admins) */}
        <Route element={<ProtectedRoute roles={['employer', 'admin']} />}>
          <Route path="/cases/new" element={<NewCase />} />
          <Route path="/cases/:caseId" element={<CaseDetail />} />
        </Route>

        {/* Admin */}
        <Route element={<ProtectedRoute roles={['admin']} />}>
          <Route path="/admin/articles" element={<Articles />} />
        </Route>

        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  )
}
