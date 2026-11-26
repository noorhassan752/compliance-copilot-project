import { QRCodeSVG } from 'qrcode.react'
import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Alert, Disclaimer, PageHeader, ScoreRing, Spinner } from '../../components/ui'
import { useAuth } from '../../context/AuthContext'
import { api } from '../../lib/api'
import { DOCS, DOC_STATUS } from '../../lib/constants'

export default function Readiness() {
  const { user } = useAuth()
  const [params] = useSearchParams()
  const [data, setData] = useState(null)
  const [form, setForm] = useState(null)
  const [msg, setMsg] = useState({})
  const [busy, setBusy] = useState(false)
  const [copied, setCopied] = useState(false)

  const load = (d) => {
    setData(d)
    setForm({
      legal_status: d.legal_status, eac_national: d.eac_national, registered_location: d.registered_location,
      profession: d.profession, is_shared: d.is_shared, documents: d.documents,
    })
  }

  useEffect(() => {
    api('/api/readiness/me').then(load).catch((e) => setMsg({ type: 'error', text: e.message }))
  }, [])

  if (!form) return msg.text ? <Alert>{msg.text}</Alert> : <Spinner className="py-20" />

  const setDoc = (key, patch) => setForm({ ...form, documents: { ...form.documents, [key]: { ...form.documents[key], ...patch } } })

  const save = async (e) => {
    e?.preventDefault()
    setBusy(true)
    setMsg({})
    try {
      load(await api('/api/readiness/me', { method: 'PUT', body: form }))
      setMsg({ type: 'success', text: 'Saved. Your score and next steps are updated.' })
    } catch (err) {
      setMsg({ type: 'error', text: err.message })
    } finally {
      setBusy(false)
    }
  }

  const shareUrl = `${window.location.origin}/r/${data.share_slug}`
  const copy = async () => {
    try { await navigator.clipboard.writeText(shareUrl); setCopied(true); setTimeout(() => setCopied(false), 2000) } catch { window.prompt('Copy your link:', shareUrl) }
  }

  return (
    <div>
      <PageHeader title={`Hello, ${user.full_name.split(' ')[0]}`} subtitle="Track your documents and see what you still need to start formal work."
        action={<Link to="/copilot" className="btn-secondary">Ask a question</Link>} />
      {params.get('welcome') && <div className="mb-4"><Alert type="info">Welcome! Tell us which documents you have. We never ask for document numbers.</Alert></div>}

      <div className="grid gap-6 lg:grid-cols-[1fr_340px]">
        <form onSubmit={save} className="space-y-6">
          <div className="card space-y-4">
            <h2 className="font-bold">About you</h2>
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label className="label" htmlFor="status">Status in Kenya</label>
                <select id="status" className="input" value={form.legal_status} onChange={(e) => setForm({ ...form, legal_status: e.target.value })}>
                  <option value="recognised_refugee">Recognised refugee</option>
                  <option value="asylum_seeker">Asylum seeker (waiting for decision)</option>
                </select>
              </div>
              <div>
                <label className="label" htmlFor="prof">Profession</label>
                <input id="prof" className="input" maxLength={120} value={form.profession} onChange={(e) => setForm({ ...form, profession: e.target.value })} />
              </div>
              <div>
                <label className="label" htmlFor="loc">Where you are registered</label>
                <input id="loc" className="input" maxLength={120} placeholder="e.g. Kakuma, Dadaab, Nairobi" value={form.registered_location}
                  onChange={(e) => setForm({ ...form, registered_location: e.target.value })} />
              </div>
              <label className="flex items-center gap-2 self-end pb-2 text-sm">
                <input type="checkbox" className="h-4 w-4 accent-brand-700" checked={form.eac_national} onChange={(e) => setForm({ ...form, eac_national: e.target.checked })} />
                I am a citizen of an East African Community country
              </label>
            </div>
          </div>

          <div className="card">
            <h2 className="font-bold">My documents</h2>
            <p className="text-sm text-slate-500">Only the status is saved, never numbers or photos. "Verified" means programme staff saw the original.</p>
            <ul className="mt-4 divide-y divide-slate-100">
              {DOCS.map(([key, label, hint, hasExpiry]) => {
                const doc = form.documents[key] || { status: 'none' }
                return (
                  <li key={key} className="grid gap-2 py-4 sm:grid-cols-[1fr_auto] sm:items-center">
                    <div>
                      <p className="font-medium">
                        {label} {doc.verified && <span className="chip ml-1 bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200">Verified</span>}
                      </p>
                      <p className="text-xs text-slate-500">{hint}</p>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      <select className="input !w-auto !py-2" value={doc.status} aria-label={`${label} status`}
                        onChange={(e) => setDoc(key, { status: e.target.value, expiry: e.target.value === 'have' ? doc.expiry : null })}>
                        {DOC_STATUS.map(([v, t]) => <option key={v} value={v}>{t}</option>)}
                      </select>
                      {hasExpiry && doc.status === 'have' && (
                        <input type="date" className="input !w-auto !py-2" aria-label={`${label} expiry date`} value={doc.expiry || ''}
                          onChange={(e) => setDoc(key, { expiry: e.target.value || null })} />
                      )}
                    </div>
                  </li>
                )
              })}
            </ul>
          </div>

          <div className="card">
            <label className="flex items-start gap-3 text-sm">
              <input type="checkbox" className="mt-1 h-4 w-4 accent-brand-700" checked={form.is_shared} onChange={(e) => setForm({ ...form, is_shared: e.target.checked })} />
              <span><span className="font-semibold">Share my readiness with employers</span><br />
                <span className="text-slate-600">Creates a link showing your name, profession and document statuses. You can turn it off any time.</span></span>
            </label>
          </div>
          <div className="space-y-3">
            <Alert type={msg.type || 'error'} onClose={() => setMsg({})}>{msg.text}</Alert>
            <button className="btn-primary" disabled={busy}>{busy ? 'Saving...' : 'Save'}</button>
          </div>
        </form>

        <aside className="space-y-6">
          <div className="card flex items-center gap-4">
            <ScoreRing score={data.score} size="lg" label="Work readiness" />
            <div>
              <p className="font-bold">Work readiness</p>
              <p className="text-sm text-slate-600">Refugee ID, Class M permit, KRA PIN, SHA, NSSF and mobile money.</p>
            </div>
          </div>
          <div className="card">
            <h2 className="font-bold">Your next steps</h2>
            {data.next_steps.length === 0 ? (
              <p className="mt-2 text-sm text-emerald-700">You have everything needed. Well done!</p>
            ) : (
              <ol className="mt-3 space-y-3 text-sm">
                {data.next_steps.map((s, i) => (
                  <li key={s.key}>
                    <p className="font-semibold">{i + 1}. {s.label}</p>
                    <p className="text-slate-600">{s.advice}</p>
                    <Link to={`/guides/${s.kb_slug}`} className="text-xs font-semibold text-brand-700">Read the guide</Link>
                  </li>
                ))}
              </ol>
            )}
          </div>
          {data.is_shared && (
            <div className="card text-center">
              <p className="font-bold">Your readiness link</p>
              <QRCodeSVG value={shareUrl} size={140} className="mx-auto mt-3" />
              <p className="mt-2 break-all font-mono text-xs text-slate-500">Code: {data.share_slug}</p>
              <div className="mt-3 flex justify-center gap-2">
                <button type="button" className="btn-primary !py-2" onClick={copy}>{copied ? 'Copied!' : 'Copy link'}</button>
                <a className="btn-secondary !py-2" href={shareUrl} target="_blank" rel="noreferrer">Preview</a>
              </div>
            </div>
          )}
          <Disclaimer />
        </aside>
      </div>
    </div>
  )
}
