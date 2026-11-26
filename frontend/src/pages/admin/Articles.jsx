import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Alert, PageHeader, Spinner } from '../../components/ui'
import { api } from '../../lib/api'
import { formatDate } from '../../lib/constants'

const EMPTY = { slug: '', title: '', category: '', summary: '', body: '', sourcesText: '', last_reviewed: new Date().toISOString().slice(0, 10), is_published: true }

function toForm(a) {
  return { ...a, sourcesText: a.sources.map((s) => `${s.title} | ${s.url}`).join('\n') }
}

function parseSources(text) {
  return text.split('\n').map((l) => l.trim()).filter(Boolean).map((line) => {
    const [title, url] = line.split('|').map((p) => p.trim())
    return { title: url ? title : line, url: url || title }
  })
}

export default function Articles() {
  const [articles, setArticles] = useState(null)
  const [form, setForm] = useState(null)
  const [editingId, setEditingId] = useState(null)
  const [msg, setMsg] = useState({})
  const [busy, setBusy] = useState(false)

  const load = () => api('/api/admin/articles').then(setArticles).catch((e) => setMsg({ type: 'error', text: e.message }))
  useEffect(() => { load() }, [])

  const set = (f) => (e) => setForm({ ...form, [f]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })

  const save = async (e) => {
    e.preventDefault()
    setBusy(true)
    setMsg({})
    const body = { slug: form.slug.trim(), title: form.title.trim(), category: form.category.trim(), summary: form.summary.trim(),
      body: form.body.trim(), sources: parseSources(form.sourcesText), last_reviewed: form.last_reviewed, is_published: form.is_published }
    try {
      if (editingId) await api(`/api/admin/articles/${editingId}`, { method: 'PUT', body })
      else await api('/api/admin/articles', { method: 'POST', body })
      setMsg({ type: 'success', text: 'Saved. The Copilot uses the new content immediately.' })
      setForm(null)
      setEditingId(null)
      load()
    } catch (err) {
      setMsg({ type: 'error', text: err.message })
    } finally {
      setBusy(false)
    }
  }

  const remove = async (a) => {
    if (!window.confirm(`Delete "${a.title}"? This cannot be undone.`)) return
    try {
      await api(`/api/admin/articles/${a.id}`, { method: 'DELETE' })
      load()
    } catch (err) {
      setMsg({ type: 'error', text: err.message })
    }
  }

  if (!articles) return msg.text ? <Alert>{msg.text}</Alert> : <Spinner className="py-20" />

  return (
    <div>
      <PageHeader title="Knowledge base" subtitle="The Copilot may only answer from these articles. Keep them accurate and dated."
        action={!form && <button className="btn-primary" onClick={() => { setForm(EMPTY); setEditingId(null) }}>New article</button>} />
      <div className="mb-4"><Alert type={msg.type || 'error'} onClose={() => setMsg({})}>{msg.text}</Alert></div>

      {form && (
        <form onSubmit={save} className="card mb-6 space-y-4">
          <h2 className="font-bold">{editingId ? 'Edit article' : 'New article'}</h2>
          <div className="grid gap-4 sm:grid-cols-3">
            <div><label className="label" htmlFor="slug">Slug</label><input id="slug" className="input font-mono" value={form.slug} onChange={set('slug')} placeholder="kra-pin-refugees" /></div>
            <div><label className="label" htmlFor="cat">Category</label><input id="cat" className="input" value={form.category} onChange={set('category')} /></div>
            <div><label className="label" htmlFor="rev">Last reviewed</label><input id="rev" type="date" className="input" value={form.last_reviewed} onChange={set('last_reviewed')} /></div>
          </div>
          <div><label className="label" htmlFor="title">Title</label><input id="title" className="input" value={form.title} onChange={set('title')} /></div>
          <div><label className="label" htmlFor="sum">Summary (one sentence)</label><input id="sum" className="input" value={form.summary} onChange={set('summary')} maxLength={400} /></div>
          <div><label className="label" htmlFor="body">Body (blank line = new paragraph, "- " = bullet)</label><textarea id="body" rows="10" className="input" value={form.body} onChange={set('body')} /></div>
          <div><label className="label" htmlFor="src">Sources (one per line: Title | https://url)</label><textarea id="src" rows="3" className="input font-mono text-xs" value={form.sourcesText} onChange={set('sourcesText')} /></div>
          <label className="flex items-center gap-2 text-sm"><input type="checkbox" className="h-4 w-4 accent-brand-700" checked={form.is_published} onChange={set('is_published')} /> Published (visible and used by the Copilot)</label>
          <div className="flex gap-2">
            <button className="btn-primary" disabled={busy}>{busy ? 'Saving...' : 'Save article'}</button>
            <button type="button" className="btn-secondary" onClick={() => { setForm(null); setEditingId(null) }}>Cancel</button>
          </div>
        </form>
      )}

      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white">
        <table className="w-full min-w-[640px] text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr><th className="px-4 py-3">Article</th><th className="px-4 py-3">Category</th><th className="px-4 py-3">Reviewed</th><th className="px-4 py-3" /></tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {articles.map((a) => (
              <tr key={a.id} className={a.is_published ? '' : 'opacity-60'}>
                <td className="px-4 py-3"><Link to={`/guides/${a.slug}`} className="font-semibold hover:text-brand-700">{a.title}</Link>{!a.is_published && <span className="chip ml-2 bg-slate-100">Draft</span>}</td>
                <td className="px-4 py-3">{a.category}</td>
                <td className="px-4 py-3">{formatDate(a.last_reviewed)}</td>
                <td className="px-4 py-3 text-right">
                  <div className="flex justify-end gap-2">
                    <button className="btn-secondary !py-1.5" onClick={() => { setForm(toForm(a)); setEditingId(a.id); window.scrollTo({ top: 0, behavior: 'smooth' }) }}>Edit</button>
                    <button className="btn-danger !py-1.5" onClick={() => remove(a)}>Delete</button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
