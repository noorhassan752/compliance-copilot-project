import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import CaseFactsForm, { DEFAULT_FACTS } from '../../components/CaseFactsForm'
import { Alert, Disclaimer, PageHeader } from '../../components/ui'
import { api } from '../../lib/api'

export default function NewCase() {
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const [candidate, setCandidate] = useState('')
  const [role, setRole] = useState('')
  const [facts, setFacts] = useState(DEFAULT_FACTS)
  const [code, setCode] = useState('')
  const [linked, setLinked] = useState(null)
  const [error, setError] = useState('')
  const [info, setInfo] = useState('')
  const [busy, setBusy] = useState(false)

  const prefill = async () => {
    setError('')
    setInfo('')
    let slug = code.trim()
    const m = slug.match(/\/r\/([^/?#]+)/)
    if (m) slug = m[1] // accept a full link as well as a code
    if (!slug) return setError('Enter the readiness code or link the candidate shared with you.')
    try {
      const data = await api(`/api/cases/prefill/${encodeURIComponent(slug)}`)
      setCandidate(data.candidate_name)
      setFacts({ ...facts, ...data.facts })
      setLinked(slug)
      setInfo(`Pre-filled from ${data.candidate_name}'s shared readiness profile. Check the answers below.`)
    } catch (err) {
      setError(err.message)
    }
  }

  const submit = async (e) => {
    e.preventDefault()
    if (candidate.trim().length < 2) return setError('Enter the candidate name.')
    if (role.trim().length < 2) return setError('Enter the job title.')
    setBusy(true)
    setError('')
    try {
      const created = await api('/api/cases', {
        method: 'POST',
        body: { candidate_name: candidate.trim(), role_title: role.trim(), linked_slug: linked, facts },
      })
      navigate(`/cases/${created.id}`)
    } catch (err) {
      setError(err.message)
      setBusy(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader title="New compliance check" subtitle="Answer a few questions. You will get a cited checklist for this hire." />
      {params.get('welcome') && (
        <div className="mb-4"><Alert type="info">Welcome! Start with your first compliance check - it takes about 2 minutes.</Alert></div>
      )}

      <div className="card mb-6">
        <p className="font-semibold">Has the candidate shared a readiness code?</p>
        <p className="text-sm text-slate-500">Paste it to pre-fill their document status (optional).</p>
        <div className="mt-3 flex flex-col gap-2 sm:flex-row">
          <input className="input" placeholder="e.g. demo-dawit or https://.../r/demo-dawit" value={code} onChange={(e) => setCode(e.target.value)} />
          <button type="button" onClick={prefill} className="btn-secondary shrink-0">Pre-fill</button>
        </div>
      </div>

      <form onSubmit={submit} className="card space-y-8">
        <Alert onClose={() => setError('')}>{error}</Alert>
        <Alert type="success" onClose={() => setInfo('')}>{info}</Alert>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="label" htmlFor="cand">Candidate name</label>
            <input id="cand" className="input" value={candidate} onChange={(e) => setCandidate(e.target.value)} maxLength={120} />
          </div>
          <div>
            <label className="label" htmlFor="role">Job title</label>
            <input id="role" className="input" value={role} onChange={(e) => setRole(e.target.value)} maxLength={160} />
          </div>
        </div>
        <CaseFactsForm value={facts} onChange={setFacts} />
        <div className="flex flex-col gap-3 border-t border-slate-200 pt-6 sm:flex-row sm:items-center sm:justify-between">
          <Disclaimer className="max-w-md" />
          <button className="btn-primary" disabled={busy}>{busy ? 'Checking...' : 'Generate checklist'}</button>
        </div>
      </form>
    </div>
  )
}
