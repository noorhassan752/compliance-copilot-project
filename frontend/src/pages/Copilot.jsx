import { Fragment, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { Alert, Disclaimer } from '../components/ui'
import { useAuth } from '../context/AuthContext'
import { api } from '../lib/api'
import { LANGUAGES } from '../lib/constants'

const SUGGESTIONS = {
  employer: [
    'How does a refugee get a Class M work permit and how much does it cost?',
    'What statutory deductions do I make for a refugee employee in 2026?',
    'Can I pay my refugee employee through M-Pesa?',
    'My candidate is still an asylum seeker. Can I hire them?',
  ],
  refugee: [
    'How do I get a KRA PIN as a refugee?',
    'What documents do I need for a Class M permit?',
    'Can I register a SIM card with my Refugee ID?',
    'What did the High Court decide about refugee work permits?',
  ],
}

/** Renders answer text, turning [article-slug] citations into links. */
function AnswerText({ text, slugs }) {
  const parts = text.split(/\[([a-z0-9-]+)\]/g)
  return (
    <p className="whitespace-pre-wrap">
      {parts.map((part, i) =>
        i % 2 === 1 && slugs.has(part) ? (
          <Link key={i} to={`/guides/${part}`} className="mx-0.5 rounded bg-brand-50 px-1.5 py-0.5 text-xs font-semibold text-brand-700 hover:bg-brand-100">
            {part}
          </Link>
        ) : (
          <Fragment key={i}>{i % 2 === 1 ? `[${part}]` : part}</Fragment>
        ),
      )}
    </p>
  )
}

export default function Copilot() {
  const { user } = useAuth()
  const [lang, setLang] = useState(user.preferred_language || 'en')
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const endRef = useRef(null)

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }) }, [messages, busy])

  const ask = async (question) => {
    const q = question.trim()
    if (q.length < 3 || busy) return
    setError('')
    setInput('')
    const history = messages.slice(-6).map((m) => ({ role: m.role, content: m.content }))
    setMessages((prev) => [...prev, { role: 'user', content: q }])
    setBusy(true)
    try {
      const res = await api('/api/copilot/ask', { method: 'POST', body: { question: q, language: lang, history } })
      setMessages((prev) => [...prev, { role: 'assistant', content: res.answer, articles: res.articles, by: res.answered_by, lang: res.language }])
    } catch (err) {
      setError(err.message)
      setMessages((prev) => prev.slice(0, -1))
      setInput(q)
    } finally {
      setBusy(false)
    }
  }

  const suggestions = SUGGESTIONS[user.role] || SUGGESTIONS.employer

  return (
    <div className="mx-auto flex max-w-3xl flex-col">
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold sm:text-3xl">Ask the Compliance Copilot</h1>
          <p className="text-slate-600">Answers come only from verified guides, with citations you can check.</p>
        </div>
        <div>
          <label className="label" htmlFor="lang">Answer language</label>
          <select id="lang" className="input !w-auto" value={lang} onChange={(e) => setLang(e.target.value)}>
            {LANGUAGES.map(([c, n]) => <option key={c} value={c}>{n}</option>)}
          </select>
        </div>
      </div>

      <div className="card min-h-[360px] space-y-4" aria-live="polite">
        {messages.length === 0 && (
          <div>
            <p className="text-sm font-semibold text-slate-700">Try a question:</p>
            <div className="mt-3 grid gap-2 sm:grid-cols-2">
              {suggestions.map((s) => (
                <button key={s} onClick={() => ask(s)} className="rounded-xl border border-slate-200 p-3 text-left text-sm hover:border-brand-300 hover:bg-brand-50">{s}</button>
              ))}
            </div>
          </div>
        )}
        {messages.map((m, i) =>
          m.role === 'user' ? (
            <div key={i} className="flex justify-end">
              <div className="max-w-[85%] rounded-2xl rounded-br-sm bg-brand-700 px-4 py-2.5 text-sm text-white">{m.content}</div>
            </div>
          ) : (
            <div key={i} className="max-w-[92%]">
              <div className="rounded-2xl rounded-bl-sm bg-slate-100 px-4 py-3 text-sm text-slate-800" dir={m.lang === 'ar' ? 'rtl' : 'ltr'}>
                <AnswerText text={m.content} slugs={new Set((m.articles || []).map((a) => a.slug))} />
              </div>
              <div className="mt-1.5 flex flex-wrap items-center gap-2 text-xs text-slate-500">
                <span className="chip bg-white ring-1 ring-slate-200">{m.by === 'ai' ? 'AI answer (Groq Llama)' : 'Offline: matching guides'}</span>
                {(m.articles || []).map((a) => (
                  <Link key={a.slug} to={`/guides/${a.slug}`} className="underline hover:text-brand-700">{a.title}</Link>
                ))}
              </div>
            </div>
          ),
        )}
        {busy && <p className="text-sm text-slate-500">Searching the guides and writing an answer...</p>}
        <div ref={endRef} />
      </div>

      <form onSubmit={(e) => { e.preventDefault(); ask(input) }} className="mt-4 flex gap-2">
        <label htmlFor="q" className="sr-only">Your question</label>
        <input id="q" className="input" value={input} onChange={(e) => setInput(e.target.value)} maxLength={1000}
          placeholder="e.g. What does an employer need before a refugee's first day?" />
        <button className="btn-primary shrink-0" disabled={busy || input.trim().length < 3}>Ask</button>
      </form>
      <div className="mt-3 space-y-2">
        <Alert onClose={() => setError('')}>{error}</Alert>
        <Disclaimer />
        <p className="text-xs text-slate-500">Don't type ID or document numbers. They are not needed to answer your question.</p>
      </div>
    </div>
  )
}
