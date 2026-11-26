import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Alert, Disclaimer, EmptyState, PageHeader, Spinner } from '../components/ui'
import { api } from '../lib/api'
import { formatDate } from '../lib/constants'

export default function Guides() {
  const [all, setAll] = useState(null)
  const [results, setResults] = useState(null)
  const [q, setQ] = useState('')
  const [category, setCategory] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    api('/api/articles', { auth: false }).then((a) => { setAll(a); setResults(a) }).catch((e) => setError(e.message))
  }, [])

  const search = async (e) => {
    e?.preventDefault()
    const params = new URLSearchParams()
    if (q.trim()) params.set('q', q.trim())
    if (category) params.set('category', category)
    try {
      setResults(await api(`/api/articles?${params}`, { auth: false }))
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => { if (all) search() }, [category]) // eslint-disable-line react-hooks/exhaustive-deps

  if (error) return <Alert>{error}</Alert>
  if (!all) return <Spinner className="py-20" />
  const categories = [...new Set(all.map((a) => a.category))].sort()

  return (
    <div>
      <PageHeader title="Guides" subtitle="Plain-language, sourced guides on hiring refugees in Kenya. Each one shows when it was last checked." />
      <form onSubmit={search} className="mb-6 flex flex-col gap-2 sm:flex-row">
        <input className="input" placeholder="Search e.g. 'Class M', 'KRA PIN', 'M-Pesa'..." value={q} onChange={(e) => setQ(e.target.value)} />
        <select className="input sm:!w-56" value={category} onChange={(e) => setCategory(e.target.value)} aria-label="Category">
          <option value="">All categories</option>
          {categories.map((c) => <option key={c}>{c}</option>)}
        </select>
        <button className="btn-primary">Search</button>
      </form>
      {results.length === 0 ? (
        <EmptyState title="No guides found">Try different words, or ask the Copilot.</EmptyState>
      ) : (
        <ul className="grid gap-4 md:grid-cols-2">
          {results.map((a) => (
            <li key={a.slug}>
              <Link to={`/guides/${a.slug}`} className="card block h-full transition hover:border-brand-300 hover:shadow">
                <span className="chip bg-brand-50 text-brand-800">{a.category}</span>
                <h2 className="mt-2 font-bold">{a.title}</h2>
                <p className="mt-1 text-sm text-slate-600">{a.summary}</p>
                <p className="mt-3 text-xs text-slate-400">Last reviewed {formatDate(a.last_reviewed)} - {a.sources.length} source{a.sources.length > 1 ? 's' : ''}</p>
              </Link>
            </li>
          ))}
        </ul>
      )}
      <Disclaimer className="mt-6" />
    </div>
  )
}
