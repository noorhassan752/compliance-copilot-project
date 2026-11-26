import { Fragment, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Alert, PageHeader, Spinner, StatCard } from '../../components/ui'
import { api } from '../../lib/api'
import { DOCS, formatDate } from '../../lib/constants'

export default function AdminDashboard() {
  const [stats, setStats] = useState(null)
  const [candidates, setCandidates] = useState([])
  const [questions, setQuestions] = useState(null)
  const [error, setError] = useState('')
  const [open, setOpen] = useState(null)

  useEffect(() => {
    Promise.all([api('/api/admin/stats'), api('/api/admin/candidates'), api('/api/admin/questions')])
      .then(([s, c, q]) => { setStats(s); setCandidates(c); setQuestions(q) })
      .catch((e) => setError(e.message))
  }, [])

  const verify = async (cand, key, verified) => {
    setError('')
    try {
      const updated = await api(`/api/admin/candidates/${cand.user_id}/verify`, { method: 'POST', body: { doc_key: key, verified } })
      setCandidates(candidates.map((c) => (c.user_id === cand.user_id ? updated : c)))
    } catch (err) {
      setError(err.message)
    }
  }

  if (error && !stats) return <Alert>{error}</Alert>
  if (!stats) return <Spinner className="py-20" />
  const total = Math.max(1, stats.cases_total)

  return (
    <div>
      <PageHeader title="Programme dashboard" subtitle="Hiring outcomes, common blockers and document verification."
        action={<Link to="/admin/articles" className="btn-secondary">Manage knowledge base</Link>} />
      {!stats.ai_enabled && <div className="mb-4"><Alert type="warning">AI is offline (no GROQ_API_KEY). The Copilot is showing matching guides instead of written answers, and translation is disabled.</Alert></div>}

      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatCard label="Employers" value={stats.employers} />
        <StatCard label="Candidates" value={stats.candidates} hint={`${stats.readiness_shared} sharing readiness`} />
        <StatCard label="Hiring checks" value={stats.cases_total} hint={`${stats.cases_by_status.ready} compliant`} accent="text-emerald-600" />
        <StatCard label="Copilot questions" value={stats.questions_total} hint={`${stats.questions_7d} in the last 7 days`} accent="text-brand-700" />
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <section className="card">
          <h2 className="font-bold">Hiring checks by status</h2>
          <div className="mt-4 space-y-3 text-sm">
            {[['blocked', 'Not ready', 'bg-red-500'], ['conditional', 'Before first payroll', 'bg-amber-500'], ['ready', 'Compliant', 'bg-emerald-500']].map(([k, l, c]) => (
              <div key={k} className="grid grid-cols-[9rem_1fr_2.5rem] items-center gap-3">
                <span>{l}</span>
                <div className="h-3 overflow-hidden rounded-full bg-slate-100"><div className={`h-full ${c}`} style={{ width: `${(100 * stats.cases_by_status[k]) / total}%` }} /></div>
                <span className="text-right font-semibold">{stats.cases_by_status[k]}</span>
              </div>
            ))}
          </div>
        </section>
        <section className="card">
          <h2 className="font-bold">Most common open blockers</h2>
          <p className="text-xs text-slate-500">Where to focus advocacy and support.</p>
          <ol className="mt-3 space-y-2 text-sm">
            {stats.top_blockers.map((b) => (
              <li key={b.title} className="flex justify-between gap-3"><span>{b.title}</span><span className="font-semibold">{b.count}</span></li>
            ))}
            {stats.top_blockers.length === 0 && <li className="text-slate-500">No open blockers.</li>}
          </ol>
        </section>
      </div>

      <section className="mt-6">
        <h2 className="text-lg font-bold">Candidate document verification</h2>
        <p className="text-sm text-slate-500">Verify a document only after seeing the original in person.</p>
        <Alert onClose={() => setError('')}>{error}</Alert>
        <div className="mt-3 overflow-x-auto rounded-2xl border border-slate-200 bg-white">
          <table className="w-full min-w-[640px] text-left text-sm">
            <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
              <tr><th className="px-4 py-3">Candidate</th><th className="px-4 py-3">Status</th><th className="px-4 py-3">Readiness</th><th className="px-4 py-3">Verified docs</th><th className="px-4 py-3" /></tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {candidates.map((c) => (
                <Fragment key={c.user_id}>
                  <tr className="hover:bg-slate-50">
                    <td className="px-4 py-3"><p className="font-semibold">{c.full_name}</p><p className="text-xs text-slate-500">{c.email}</p></td>
                    <td className="px-4 py-3">{c.legal_status === 'asylum_seeker' ? 'Asylum seeker' : 'Refugee'}<p className="text-xs text-slate-500">{c.profession}</p></td>
                    <td className="px-4 py-3 font-bold">{c.score}%</td>
                    <td className="px-4 py-3">{Object.values(c.documents).filter((d) => d.verified).length}</td>
                    <td className="px-4 py-3 text-right">
                      <button className="btn-primary !py-1.5" onClick={() => setOpen(open === c.user_id ? null : c.user_id)}>{open === c.user_id ? 'Close' : 'Review'}</button>
                    </td>
                  </tr>
                  {open === c.user_id && (
                    <tr><td colSpan="5" className="bg-slate-50 px-4 py-3">
                      <ul className="grid gap-2 sm:grid-cols-2">
                        {DOCS.map(([key, label]) => {
                          const d = c.documents[key]
                          return (
                            <li key={key} className="flex items-center justify-between gap-2 rounded-lg bg-white px-3 py-2">
                              <span>{label} <span className="text-xs text-slate-500">({d.status}{d.expiry ? `, exp ${formatDate(d.expiry)}` : ''})</span></span>
                              {d.status === 'have' && (
                                <button className={d.verified ? 'btn-danger !py-1 !text-xs' : 'btn-secondary !py-1 !text-xs'} onClick={() => verify(c, key, !d.verified)}>
                                  {d.verified ? 'Unverify' : 'Mark verified'}
                                </button>
                              )}
                            </li>
                          )
                        })}
                      </ul>
                      {c.is_shared && <p className="mt-2 text-xs text-slate-500">This candidate shares their readiness profile with employers.</p>}
                    </td></tr>
                  )}
                </Fragment>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {questions && (
        <section className="card mt-6">
          <h2 className="font-bold">Recent Copilot questions</h2>
          <p className="text-xs text-slate-500">Shows what employers and candidates find confusing. Use it to improve the guides.</p>
          <ul className="mt-3 divide-y divide-slate-100 text-sm">
            {questions.recent.slice(0, 10).map((q, i) => (
              <li key={i} className="flex flex-wrap justify-between gap-2 py-2">
                <span>{q.question}</span>
                <span className="text-xs text-slate-500">{q.language} - {q.answered_by} - {formatDate(q.created_at)}</span>
              </li>
            ))}
            {questions.recent.length === 0 && <li className="py-2 text-slate-500">No questions yet.</li>}
          </ul>
        </section>
      )}
    </div>
  )
}
