import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import CaseFactsForm from '../../components/CaseFactsForm'
import { Alert, Disclaimer, Spinner, StatusBadge } from '../../components/ui'
import { api } from '../../lib/api'
import { LANGUAGES, OWNER, TIMING, formatDate, ksh } from '../../lib/constants'

function Step({ step, translated, onToggle, onNote, busy }) {
  const [open, setOpen] = useState(false)
  const [note, setNote] = useState(step.note)
  const title = translated?.title || step.title
  const detail = translated?.detail || step.detail
  return (
    <li className={`rounded-xl border bg-white p-4 ${step.done ? 'border-emerald-200' : 'border-slate-200'}`}>
      <div className="flex items-start gap-3">
        <input type="checkbox" className="mt-1 h-5 w-5 shrink-0 accent-emerald-600" checked={step.done} disabled={busy}
          onChange={() => onToggle(step)} aria-label={`Mark "${step.title}" as done`} />
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <p className={`font-semibold ${step.done ? 'text-slate-400 line-through' : ''}`}>{title}</p>
            <span className="chip bg-slate-100 text-slate-600">{step.category}</span>
            <span className="chip bg-brand-50 text-brand-800">{OWNER[step.owner]}</span>
          </div>
          <p className="mt-1 text-sm text-slate-600">{detail}</p>
          {step.done && step.done_at && <p className="mt-1 text-xs text-emerald-700">Done {formatDate(step.done_at)}</p>}
          <button className="no-print mt-2 text-xs font-semibold text-brand-700" onClick={() => setOpen(!open)}>
            {open ? 'Hide details' : 'Legal basis, sources & notes'}
          </button>
          {open && (
            <div className="mt-3 space-y-3 rounded-lg bg-slate-50 p-3 text-sm">
              {step.legal_basis && <p><span className="font-semibold">Legal basis:</span> {step.legal_basis}</p>}
              <div>
                <p className="font-semibold">Sources</p>
                <ul className="mt-1 list-disc pl-5">
                  {step.sources.map((s) => (
                    <li key={s.url}><a href={s.url} target="_blank" rel="noreferrer" className="text-brand-700 underline">{s.title}</a></li>
                  ))}
                </ul>
                {step.kb_slug && <Link to={`/guides/${step.kb_slug}`} className="mt-1 inline-block text-brand-700 underline">Read the full guide</Link>}
              </div>
              <div>
                <label className="label" htmlFor={`note-${step.id}`}>Your note</label>
                <textarea id={`note-${step.id}`} rows="2" className="input" value={note} maxLength={1000} onChange={(e) => setNote(e.target.value)} />
                <button className="btn-secondary mt-2 !py-1.5" disabled={busy || note === step.note} onClick={() => onNote(step, note)}>Save note</button>
              </div>
            </div>
          )}
          {!open && step.note && <p className="mt-1 text-xs italic text-slate-500">Note: {step.note}</p>}
        </div>
      </div>
    </li>
  )
}

export default function CaseDetail() {
  const { caseId } = useParams()
  const navigate = useNavigate()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [editing, setEditing] = useState(false)
  const [facts, setFacts] = useState(null)
  const [lang, setLang] = useState('en')
  const [translations, setTranslations] = useState({})
  const [translating, setTranslating] = useState(false)

  useEffect(() => {
    api(`/api/cases/${caseId}`).then(setData).catch((e) => setError(e.message))
  }, [caseId])

  const patch = async (step, body) => {
    const previous = data
    // Optimistic update: tick the box immediately, roll back if the server refuses.
    setData({ ...data, steps: data.steps.map((s) => (s.id === step.id ? { ...s, ...body } : s)) })
    setBusy(true)
    try {
      setData(await api(`/api/cases/${caseId}/steps/${step.id}`, { method: 'PATCH', body }))
    } catch (err) {
      setData(previous)
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const saveFacts = async () => {
    setBusy(true)
    setError('')
    try {
      setData(await api(`/api/cases/${caseId}/facts`, { method: 'PUT', body: facts }))
      setEditing(false)
      setTranslations({})
      setLang('en')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const translate = async (code) => {
    setLang(code)
    if (code === 'en' || translations[code]) return
    setTranslating(true)
    setError('')
    try {
      const items = await api(`/api/cases/${caseId}/translate`, { method: 'POST', body: { language: code } })
      setTranslations({ ...translations, [code]: Object.fromEntries(items.map((i) => [i.key, i])) })
    } catch (err) {
      setError(err.message)
      setLang('en')
    } finally {
      setTranslating(false)
    }
  }

  const remove = async () => {
    if (!window.confirm('Delete this compliance check? This cannot be undone.')) return
    try {
      await api(`/api/cases/${caseId}`, { method: 'DELETE' })
      navigate('/dashboard')
    } catch (err) {
      setError(err.message)
    }
  }

  if (!data) return error ? <Alert>{error}</Alert> : <Spinner className="py-20" />

  const done = data.steps.filter((s) => s.done).length
  const pct = Math.round((100 * done) / Math.max(1, data.steps.length))
  const groups = Object.keys(TIMING).map((t) => [t, data.steps.filter((s) => s.timing === t)]).filter(([, s]) => s.length)
  const tr = translations[lang] || {}

  return (
    <div>
      <Link to="/dashboard" className="no-print text-sm font-semibold text-brand-700">&larr; All hires</Link>
      <div className="mt-2 flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <h1 className="text-2xl font-bold sm:text-3xl">{data.candidate_name}</h1>
          <p className="text-slate-600">{data.role_title} - checked {formatDate(data.updated_at || data.created_at)}</p>
          <div className="mt-3"><StatusBadge status={data.status} /></div>
        </div>
        <div className="no-print flex flex-wrap gap-2">
          <select className="input !w-auto" value={lang} onChange={(e) => translate(e.target.value)} aria-label="Checklist language" disabled={translating}>
            {LANGUAGES.map(([c, n]) => <option key={c} value={c}>{c === 'en' ? 'English' : `Translate: ${n}`}</option>)}
          </select>
          <button className="btn-secondary" onClick={() => { setFacts(data.facts); setEditing(!editing) }}>{editing ? 'Cancel edit' : 'Update answers'}</button>
          <button className="btn-secondary" onClick={() => window.print()}>Print / PDF</button>
          <button className="btn-danger" onClick={remove}>Delete</button>
        </div>
      </div>

      <div className="mt-4 space-y-3">
        <Alert onClose={() => setError('')}>{error}</Alert>
        {translating && <Spinner label="Translating checklist with AI..." />}
        {lang !== 'en' && !translating && translations[lang] && (
          <Alert type="info">AI translation for sharing with the candidate. The English version is authoritative.</Alert>
        )}
      </div>

      {editing && (
        <div className="card no-print mt-6">
          <CaseFactsForm value={facts} onChange={setFacts} />
          <div className="mt-6 flex gap-2">
            <button className="btn-primary" onClick={saveFacts} disabled={busy}>{busy ? 'Updating...' : 'Update checklist'}</button>
            <button className="btn-secondary" onClick={() => setEditing(false)}>Cancel</button>
          </div>
          <p className="mt-2 text-xs text-slate-500">Steps you already ticked stay ticked if they still apply.</p>
        </div>
      )}

      <div className="mt-6 grid gap-6 lg:grid-cols-[1fr_320px]">
        <div className="space-y-8">
          {groups.map(([timing, steps]) => (
            <section key={timing}>
              <h2 className="font-bold">{TIMING[timing].label} <span className="text-sm font-normal text-slate-500">({steps.filter((s) => s.done).length}/{steps.length})</span></h2>
              <p className="text-sm text-slate-500">{TIMING[timing].hint}</p>
              <ul className="mt-3 space-y-3">
                {steps.map((s) => (
                  <Step key={s.id} step={s} translated={tr[s.key]} busy={busy}
                    onToggle={(step) => patch(step, { done: !step.done })} onNote={(step, note) => patch(step, { note })} />
                ))}
              </ul>
            </section>
          ))}
        </div>

        <aside className="space-y-6">
          <div className="card">
            <p className="text-sm font-semibold">Progress</p>
            <div className="mt-2 h-3 overflow-hidden rounded-full bg-slate-200">
              <div className="h-full bg-emerald-500 transition-all" style={{ width: `${pct}%` }} />
            </div>
            <p className="mt-1 text-sm text-slate-600">{done} of {data.steps.length} steps done</p>
          </div>
          {data.payroll && (
            <div className="card">
              <p className="font-semibold">Monthly payroll estimate</p>
              <dl className="mt-3 space-y-1.5 text-sm">
                {[['Gross salary', data.payroll.gross], ['NSSF (employee)', -data.payroll.nssf_employee], ['SHIF', -data.payroll.shif],
                  ['Housing Levy', -data.payroll.housing_levy], ['PAYE', -data.payroll.paye]].map(([k, v]) => (
                  <div key={k} className="flex justify-between"><dt className="text-slate-600">{k}</dt><dd>{ksh(v)}</dd></div>
                ))}
                <div className="flex justify-between border-t border-slate-200 pt-2 font-bold"><dt>Net pay</dt><dd>{ksh(data.payroll.net_pay)}</dd></div>
                <div className="flex justify-between text-slate-600"><dt>Total employer cost</dt><dd>{ksh(data.payroll.employer_total_cost)}</dd></div>
              </dl>
              <p className="mt-2 text-xs text-slate-500">Rates as of {formatDate(data.payroll.as_of)}. <Link className="underline" to="/payroll">Open calculator</Link></p>
            </div>
          )}
          {data.linked_slug && (
            <div className="card text-sm">
              <p className="font-semibold">Linked readiness profile</p>
              <a className="text-brand-700 underline" href={`/r/${data.linked_slug}`} target="_blank" rel="noreferrer">View candidate's shared profile</a>
            </div>
          )}
          <Disclaimer />
        </aside>
      </div>
    </div>
  )
}
