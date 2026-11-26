import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { Alert, Disclaimer, Spinner } from '../components/ui'
import { useAuth } from '../context/AuthContext'
import { api } from '../lib/api'
import { formatDate } from '../lib/constants'

/** Renders the article body: blank lines = paragraphs, lines starting with "- " = bullet lists. */
function Body({ text }) {
  return text.split(/\n\n+/).map((block, i) => {
    const lines = block.split('\n')
    const bullets = lines.filter((l) => l.startsWith('- '))
    const intro = lines.filter((l) => !l.startsWith('- '))
    return (
      <div key={i} className="mt-4">
        {intro.length > 0 && <p>{intro.join(' ')}</p>}
        {bullets.length > 0 && <ul className="mt-2 list-disc space-y-1 pl-6">{bullets.map((b) => <li key={b}>{b.slice(2)}</li>)}</ul>}
      </div>
    )
  })
}

export default function Guide() {
  const { slug } = useParams()
  const { user } = useAuth()
  const [a, setA] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    setA(null)
    api(`/api/articles/${encodeURIComponent(slug)}`, { auth: false }).then(setA).catch((e) => setError(e.message))
  }, [slug])

  if (error) return <div className="mx-auto max-w-2xl"><Alert>{error}</Alert><Link to="/guides" className="btn-secondary mt-4">All guides</Link></div>
  if (!a) return <Spinner className="py-20" />

  return (
    <article className="mx-auto max-w-3xl">
      <Link to="/guides" className="text-sm font-semibold text-brand-700">&larr; All guides</Link>
      <div className="card mt-3">
        <span className="chip bg-brand-50 text-brand-800">{a.category}</span>
        <h1 className="mt-3 text-2xl font-bold sm:text-3xl">{a.title}</h1>
        <p className="mt-2 text-lg text-slate-600">{a.summary}</p>
        <div className="text-slate-800"><Body text={a.body} /></div>
        <div className="mt-8 rounded-xl bg-slate-50 p-4">
          <p className="font-semibold">Sources</p>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-sm">
            {a.sources.map((s) => <li key={s.url}><a href={s.url} target="_blank" rel="noreferrer" className="text-brand-700 underline">{s.title}</a></li>)}
          </ul>
          <p className="mt-3 text-xs text-slate-500">Last reviewed {formatDate(a.last_reviewed)}</p>
        </div>
      </div>
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
        <Disclaimer className="max-w-lg" />
        <Link to={user ? '/copilot' : '/login'} className="btn-secondary">Ask a follow-up question</Link>
      </div>
    </article>
  )
}
