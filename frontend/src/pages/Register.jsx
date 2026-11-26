import { useState } from 'react'
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom'
import { Alert } from '../components/ui'
import { useAuth } from '../context/AuthContext'
import { LANGUAGES } from '../lib/constants'

export default function Register() {
  const { user, register } = useAuth()
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const [form, setForm] = useState({
    full_name: '', email: '', password: '', confirm: '', organization: '',
    role: params.get('role') === 'refugee' ? 'refugee' : 'employer',
    preferred_language: 'en',
  })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [justRegistered, setJustRegistered] = useState(false)

  // Already logged in (and not mid-registration)? Go to the dashboard.
  if (user && !justRegistered) return <Navigate to="/dashboard" replace />

  const set = (field) => (e) => setForm({ ...form, [field]: e.target.value })

  const validate = () => {
    if (form.full_name.trim().length < 2) return 'Please enter your full name.'
    if (!/^\S+@\S+\.\S+$/.test(form.email)) return 'Please enter a valid email address.'
    if (form.password.length < 8) return 'Password must be at least 8 characters.'
    if (!/[A-Za-z]/.test(form.password) || !/\d/.test(form.password)) return 'Password must contain a letter and a number.'
    if (form.password !== form.confirm) return 'Passwords do not match.'
    if (form.role === 'employer' && !form.organization.trim()) return 'Please enter your organisation name.'
    return ''
  }

  const submit = async (e) => {
    e.preventDefault()
    const problem = validate()
    if (problem) return setError(problem)
    setError('')
    setBusy(true)
    setJustRegistered(true)
    try {
      const u = await register({
        full_name: form.full_name.trim(), email: form.email.trim(), password: form.password,
        role: form.role, organization: form.role === 'employer' ? form.organization.trim() : null,
        preferred_language: form.preferred_language,
      })
      navigate(u.role === 'refugee' ? '/dashboard?welcome=1' : '/cases/new?welcome=1', { replace: true })
    } catch (err) {
      setJustRegistered(false)
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mx-auto max-w-md">
      <div className="card">
        <h1 className="text-2xl font-bold">Create your account</h1>
        <p className="mt-1 text-sm text-slate-600">Free for employers and refugee professionals.</p>

        <div className="mt-6 grid grid-cols-2 gap-2 rounded-xl bg-slate-100 p-1" role="radiogroup" aria-label="Account type">
          {[['employer', 'I am hiring'], ['refugee', 'I am looking for work']].map(([value, label]) => (
            <button key={value} type="button" role="radio" aria-checked={form.role === value}
              onClick={() => setForm({ ...form, role: value })}
              className={`rounded-lg px-3 py-2 text-sm font-semibold ${form.role === value ? 'bg-white text-brand-800 shadow' : 'text-slate-600'}`}>
              {label}
            </button>
          ))}
        </div>

        <form onSubmit={submit} className="mt-5 space-y-4" noValidate>
          <Alert onClose={() => setError('')}>{error}</Alert>
          <div>
            <label className="label" htmlFor="full_name">Full name</label>
            <input id="full_name" className="input" autoComplete="name" value={form.full_name} onChange={set('full_name')} />
          </div>
          {form.role === 'employer' && (
            <div>
              <label className="label" htmlFor="organization">Organisation</label>
              <input id="organization" className="input" autoComplete="organization" value={form.organization} onChange={set('organization')} />
            </div>
          )}
          <div>
            <label className="label" htmlFor="email">Email</label>
            <input id="email" type="email" className="input" autoComplete="email" value={form.email} onChange={set('email')} />
          </div>
          <div>
            <label className="label" htmlFor="lang">Preferred language</label>
            <select id="lang" className="input" value={form.preferred_language} onChange={set('preferred_language')}>
              {LANGUAGES.map(([code, name]) => <option key={code} value={code}>{name}</option>)}
            </select>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="label" htmlFor="password">Password</label>
              <input id="password" type="password" className="input" autoComplete="new-password" value={form.password} onChange={set('password')} />
            </div>
            <div>
              <label className="label" htmlFor="confirm">Confirm</label>
              <input id="confirm" type="password" className="input" autoComplete="new-password" value={form.confirm} onChange={set('confirm')} />
            </div>
          </div>
          <p className="text-xs text-slate-500">At least 8 characters, with a letter and a number.</p>
          <button className="btn-primary w-full" disabled={busy}>{busy ? 'Creating account...' : 'Create account'}</button>
        </form>
        <p className="mt-4 text-center text-sm text-slate-600">
          Already registered? <Link to="/login" className="font-semibold text-brand-700">Log in</Link>
        </p>
      </div>
    </div>
  )
}
