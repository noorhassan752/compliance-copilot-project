import { useEffect, useState } from 'react'
import { Link, NavLink, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Spinner } from './ui'

const NAV = {
  employer: [
    ['/dashboard', 'My hires'],
    ['/cases/new', 'New compliance check'],
    ['/copilot', 'Ask the Copilot'],
    ['/payroll', 'Payroll calculator'],
    ['/guides', 'Guides'],
  ],
  refugee: [
    ['/dashboard', 'My work readiness'],
    ['/copilot', 'Ask the Copilot'],
    ['/payroll', 'My net pay'],
    ['/guides', 'Guides'],
  ],
  admin: [
    ['/dashboard', 'Admin dashboard'],
    ['/admin/articles', 'Knowledge base'],
    ['/copilot', 'Copilot'],
  ],
}

const PUBLIC_NAV = [
  ['/guides', 'Guides'],
  ['/payroll', 'Payroll calculator'],
]

export function Logo({ light = false }) {
  return (
    <Link to="/" className="flex items-center gap-2 font-extrabold tracking-tight">
      <img src="/favicon.svg" alt="" className="h-8 w-8" />
      <span className={light ? 'text-white' : 'text-slate-900'}>
        Compliance<span className={light ? 'text-sun-400' : 'text-brand-700'}>Copilot</span>
      </span>
    </Link>
  )
}

function SlowServerBanner() {
  const [slow, setSlow] = useState(false)
  useEffect(() => {
    const on = () => setSlow(true)
    const off = () => setSlow(false)
    window.addEventListener('api-slow', on)
    window.addEventListener('api-done', off)
    return () => {
      window.removeEventListener('api-slow', on)
      window.removeEventListener('api-done', off)
    }
  }, [])
  if (!slow) return null
  return (
    <div className="bg-amber-100 px-4 py-2 text-center text-sm text-amber-900">
      The server is waking up (free hosting sleeps when idle). This can take up to a minute...
    </div>
  )
}

export function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)
  const location = useLocation()
  useEffect(() => setOpen(false), [location.pathname])

  const links = user ? NAV[user.role] || [] : PUBLIC_NAV
  const linkClass = ({ isActive }) =>
    `rounded-md px-3 py-2 text-sm font-medium ${isActive ? 'bg-brand-50 text-brand-800' : 'text-slate-600 hover:text-slate-900'}`

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur">
      <SlowServerBanner />
      <nav className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
        <Logo />
        <div className="hidden items-center gap-1 md:flex">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} className={linkClass} end>
              {label}
            </NavLink>
          ))}
        </div>
        <div className="hidden items-center gap-2 md:flex">
          {user ? (
            <>
              <span className="text-sm text-slate-500">
                {user.full_name} <span className="chip bg-slate-100 text-slate-600">{user.role}</span>
              </span>
              <button className="btn-secondary !py-2" onClick={() => { logout(); navigate('/') }}>
                Log out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn-secondary !py-2">Log in</Link>
              <Link to="/register" className="btn-primary !py-2">Get started</Link>
            </>
          )}
        </div>
        <button
          className="rounded-md p-2 text-slate-600 md:hidden"
          onClick={() => setOpen(!open)}
          aria-label="Toggle menu"
          aria-expanded={open}
        >
          <svg className="h-6 w-6" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
            <path strokeLinecap="round" d={open ? 'M6 6l12 12M6 18L18 6' : 'M4 7h16M4 12h16M4 17h16'} />
          </svg>
        </button>
      </nav>
      {open && (
        <div className="border-t border-slate-200 bg-white px-4 py-3 md:hidden">
          <div className="flex flex-col gap-1">
            {links.map(([to, label]) => (
              <NavLink key={to} to={to} className={linkClass} end>
                {label}
              </NavLink>
            ))}
            {user ? (
              <button className="btn-secondary mt-2" onClick={() => { logout(); navigate('/') }}>
                Log out ({user.full_name})
              </button>
            ) : (
              <div className="mt-2 grid grid-cols-2 gap-2">
                <Link to="/login" className="btn-secondary">Log in</Link>
                <Link to="/register" className="btn-primary">Get started</Link>
              </div>
            )}
          </div>
        </div>
      )}
    </header>
  )
}

export function Footer() {
  return (
    <footer className="mt-16 border-t border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl flex-col gap-2 px-4 py-6 text-sm text-slate-500 sm:flex-row sm:justify-between">
        <p>Hiring Compliance Copilot - PLP x ILO Mini Hackathon 2026, Track 2. General information, not legal advice.</p>
        <p>SDG 8 - SDG 10 - SDG 16</p>
      </div>
    </footer>
  )
}

export function AppLayout() {
  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8">
        <Outlet />
      </main>
      <Footer />
    </div>
  )
}

/** Only renders child routes for logged-in users with an allowed role. */
export function ProtectedRoute({ roles }) {
  const { user, loading } = useAuth()
  const location = useLocation()
  if (loading) return <Spinner className="py-20" label="Checking your session..." />
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  if (roles && !roles.includes(user.role)) return <Navigate to="/dashboard" replace />
  return <Outlet />
}
