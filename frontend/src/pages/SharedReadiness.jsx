import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { Alert, Disclaimer, ScoreRing, Spinner } from '../components/ui'
import { useAuth } from '../context/AuthContext'
import { api } from '../lib/api'
import { DOCS, DOC_STATUS, formatDate } from '../lib/constants'

const STATUS_STYLE = {
  have: 'bg-emerald-50 text-emerald-800 ring-emerald-200',
  applied: 'bg-amber-50 text-amber-900 ring-amber-200',
  expired: 'bg-red-50 text-red-800 ring-red-200',
  none: 'bg-slate-100 text-slate-600 ring-slate-200',
  not_needed: 'bg-slate-50 text-slate-500 ring-slate-200',
}
const STATUS_TEXT = Object.fromEntries(DOC_STATUS.map(([v]) => [v, { have: 'Has it', applied: 'Applied', expired: 'Expired', none: 'Not yet', not_needed: 'Not needed' }[v]]))

export default function SharedReadiness() {
  const { slug } = useParams()
  const { user } = useAuth()
  const [r, setR] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api(`/api/readiness/shared/${encodeURIComponent(slug)}`, { auth: false }).then(setR).catch((e) => setError(e.message))
  }, [slug])

  if (error) return <div className="mx-auto max-w-lg py-10"><Alert>{error}</Alert></div>
  if (!r) return <Spinner className="py-20" />

  return (
    <div className="mx-auto max-w-3xl">
      <div className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">
        <header className="flex flex-col gap-4 bg-brand-900 px-6 py-8 text-white sm:flex-row sm:items-center sm:justify-between sm:px-10">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.2em] text-sun-400">Work readiness profile</p>
            <h1 className="mt-2 text-3xl font-extrabold text-white">{r.full_name}</h1>
            <p className="text-brand-100">{[r.profession, r.registered_location].filter(Boolean).join(' - ')}</p>
            <p className="mt-1 text-sm text-brand-200">
              {r.legal_status === 'asylum_seeker' ? 'Asylum seeker (status pending)' : 'Recognised refugee'}
              {r.eac_national && ' - EAC citizen'}
            </p>
          </div>
          <div className="rounded-2xl bg-white p-2"><ScoreRing score={r.score} label="Readiness" /></div>
        </header>
        <div className="px-6 py-6 sm:px-10">
          <ul className="divide-y divide-slate-100">
            {DOCS.map(([key, label]) => {
              const d = r.documents[key]
              return (
                <li key={key} className="flex flex-wrap items-center justify-between gap-2 py-3">
                  <span className="font-medium">{label}</span>
                  <span className="flex items-center gap-2 text-xs">
                    {d.expiry && d.status === 'have' && <span className="text-slate-500">expires {formatDate(d.expiry)}</span>}
                    {d.verified && <span className="chip bg-emerald-600 text-white">Verified by programme</span>}
                    <span className={`chip ring-1 ${STATUS_STYLE[d.status]}`}>{STATUS_TEXT[d.status]}</span>
                  </span>
                </li>
              )
            })}
          </ul>
          <p className="mt-4 text-xs text-slate-500">
            Self-reported by the candidate unless marked "Verified". No document numbers are stored or shown. Updated {formatDate(r.updated_at)}.
          </p>
        </div>
      </div>
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
        <Disclaimer className="max-w-md" />
        {user?.role === 'employer' ? (
          <Link to="/cases/new" className="btn-primary">Start a compliance check</Link>
        ) : (
          <Link to="/register" className="btn-secondary">Employer? Create a free account</Link>
        )}
      </div>
    </div>
  )
}
