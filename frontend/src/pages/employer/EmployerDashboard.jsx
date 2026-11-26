import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { Alert, EmptyState, PageHeader, Spinner, StatCard, StatusBadge } from '../../components/ui'
import { useAuth } from '../../context/AuthContext'
import { api } from '../../lib/api'
import { formatDate } from '../../lib/constants'

export default function EmployerDashboard() {
  const { user } = useAuth()
  const [cases, setCases] = useState(null)
  const [error, setError] = useState('')
  const [filter, setFilter] = useState('all')
  const [q, setQ] = useState('')

  useEffect(() => {
    api('/api/cases').then(setCases).catch((e) => setError(e.message))
  }, [])

  const visible = useMemo(() => {
    if (!cases) return []
    return cases
      .filter((c) => filter === 'all' || c.status === filter)
      .filter((c) => !q.trim() || `${c.candidate_name} ${c.role_title}`.toLowerCase().includes(q.toLowerCase().trim()))
  }, [cases, filter, q])

  if (error) return <Alert>{error}</Alert>
  if (!cases) return <Spinner className="py-20" />

  const count = (s) => cases.filter((c) => c.status === s).length

  return (
    <div>
      <PageHeader title={user.organization || 'My hires'} subtitle="Track the compliance status of every refugee hire."
        action={<Link to="/cases/new" className="btn-primary">New compliance check</Link>} />

      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatCard label="Hires tracked" value={cases.length} />
        <StatCard label="Not ready" value={count('blocked')} accent="text-red-600" />
        <StatCard label="Before 1st payroll" value={count('conditional')} accent="text-amber-600" />
        <StatCard label="Compliant" value={count('ready')} accent="text-emerald-600" />
      </div>

      {cases.length === 0 ? (
        <div className="mt-6">
          <EmptyState title="No compliance checks yet" action={<Link to="/cases/new" className="btn-primary">Start your first check</Link>}>
            Answer a few questions about a candidate to get a cited, step-by-step checklist.
          </EmptyState>
        </div>
      ) : (
        <>
          <div className="mb-3 mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex flex-wrap gap-2">
              {[['all', 'All'], ['blocked', 'Not ready'], ['conditional', 'Before payroll'], ['ready', 'Compliant']].map(([v, l]) => (
                <button key={v} onClick={() => setFilter(v)}
                  className={`chip !px-3 !py-1 ${filter === v ? 'bg-slate-900 text-white' : 'bg-white text-slate-600 ring-1 ring-slate-200'}`}>{l}</button>
              ))}
            </div>
            <input className="input sm:max-w-xs" placeholder="Search candidate or role..." value={q} onChange={(e) => setQ(e.target.value)} />
          </div>
          <ul className="grid gap-4 md:grid-cols-2">
            {visible.map((c) => (
              <li key={c.id}>
                <Link to={`/cases/${c.id}`} className="card block transition hover:border-brand-300 hover:shadow">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="font-bold">{c.candidate_name}</p>
                      <p className="text-sm text-slate-500">{c.role_title}</p>
                    </div>
                    <StatusBadge status={c.status} />
                  </div>
                  <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-200">
                    <div className="h-full bg-emerald-500" style={{ width: `${(100 * c.steps_done) / Math.max(1, c.steps_total)}%` }} />
                  </div>
                  <p className="mt-2 text-xs text-slate-500">
                    {c.steps_done}/{c.steps_total} steps done
                    {c.blockers > 0 && <span className="font-semibold text-red-600"> - {c.blockers} blocker{c.blockers > 1 ? 's' : ''}</span>}
                    {' '}- updated {formatDate(c.updated_at || c.created_at)}
                  </p>
                </Link>
              </li>
            ))}
            {visible.length === 0 && <li className="text-sm text-slate-500">No hires match this filter.</li>}
          </ul>
        </>
      )}
    </div>
  )
}
