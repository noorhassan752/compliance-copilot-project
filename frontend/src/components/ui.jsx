/* Small reusable UI building blocks. */
import { CASE_STATUS } from '../lib/constants'

export function Spinner({ label = 'Loading...', className = '' }) {
  return (
    <div className={`flex items-center gap-3 text-sm text-slate-500 ${className}`} role="status">
      <span className="h-5 w-5 animate-spin rounded-full border-2 border-slate-300 border-t-brand-600" />
      {label}
    </div>
  )
}

export function Alert({ type = 'error', children, onClose }) {
  if (!children) return null
  const styles = {
    error: 'border-red-200 bg-red-50 text-red-800',
    success: 'border-emerald-200 bg-emerald-50 text-emerald-800',
    info: 'border-sky-200 bg-sky-50 text-sky-800',
    warning: 'border-amber-200 bg-amber-50 text-amber-900',
  }
  return (
    <div className={`flex items-start justify-between gap-3 rounded-lg border px-4 py-3 text-sm ${styles[type]}`} role="alert">
      <div>{children}</div>
      {onClose && (
        <button onClick={onClose} className="font-bold opacity-60 hover:opacity-100" aria-label="Dismiss">
          x
        </button>
      )}
    </div>
  )
}

export function PageHeader({ title, subtitle, action }) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">{title}</h1>
        {subtitle && <p className="mt-1 text-slate-600">{subtitle}</p>}
      </div>
      {action}
    </div>
  )
}

export function EmptyState({ title, children, action }) {
  return (
    <div className="rounded-2xl border border-dashed border-slate-300 bg-white px-6 py-10 text-center">
      <p className="font-semibold text-slate-800">{title}</p>
      {children && <p className="mx-auto mt-1 max-w-md text-sm text-slate-500">{children}</p>}
      {action && <div className="mt-4">{action}</div>}
    </div>
  )
}

export function StatCard({ label, value, hint, accent = 'text-slate-900' }) {
  return (
    <div className="card !p-4">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</p>
      <p className={`mt-1 text-3xl font-extrabold ${accent}`}>{value}</p>
      {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
    </div>
  )
}

export function StatusBadge({ status }) {
  const info = CASE_STATUS[status] || CASE_STATUS.blocked
  return (
    <span className={`chip ${info.classes}`}>
      <span className={`h-1.5 w-1.5 rounded-full ${info.dot}`} />
      {info.label}
    </span>
  )
}

export function ScoreRing({ score, size = 'md', label }) {
  const hex = score >= 80 ? '#059669' : score >= 50 ? '#ec9a0c' : '#dc2626'
  const dims = size === 'lg' ? 'h-28 w-28 text-3xl' : 'h-20 w-20 text-xl'
  const angle = Math.round((score / 100) * 360)
  return (
    <div className={`grid shrink-0 place-items-center rounded-full ${dims}`}
      style={{ background: `conic-gradient(${hex} ${angle}deg, #e2e8f0 ${angle}deg)` }}
      role="img" aria-label={`${label || 'Score'} ${score} out of 100`}>
      <div className="grid h-[78%] w-[78%] place-items-center rounded-full bg-white font-extrabold" style={{ color: hex }}>
        {score}%
      </div>
    </div>
  )
}

export function Disclaimer({ className = '' }) {
  return (
    <p className={`text-xs text-slate-500 ${className}`}>
      General information based on Kenyan rules checked on 26 Nov 2026 - not legal advice. Confirm with DRS, the Directorate of
      Immigration Services, KRA, NSSF or SHA before acting.
    </p>
  )
}
