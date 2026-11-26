import { Link } from 'react-router-dom'
import { StatusBadge } from '../components/ui'
import { useAuth } from '../context/AuthContext'

const FEATURES = [
  ['Compliance check in 2 minutes', 'Answer a few questions about the candidate. Get a checklist of exactly what must happen before day one and before the first payroll.'],
  ['Every step cites the law', 'Refugees Act 2021, Class M permit, KRA, NSSF, SHIF and Housing Levy, each with its legal basis and official source.'],
  ['AI Copilot in 5 languages', 'Ask in English, Kiswahili, Somali, Arabic or French. Answers come only from a verified knowledge base, with citations.'],
  ['Payroll you can trust', 'Exact 2026 PAYE, NSSF Year 4, SHIF and Housing Levy deductions, showing net pay and total employer cost.'],
]

export default function Landing() {
  const { user } = useAuth()
  return (
    <div className="-my-8">
      <section className="full-bleed relative overflow-hidden bg-brand-900 px-4 py-16 text-white sm:py-24">
        <div className="pointer-events-none absolute -right-24 -top-24 h-96 w-96 rounded-full bg-brand-500/40 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-32 left-10 h-80 w-80 rounded-full bg-sun-400/20 blur-3xl" />
        <div className="relative mx-auto grid max-w-6xl items-center gap-12 lg:grid-cols-2">
          <div>
            <p className="chip bg-white/10 text-sun-400 ring-1 ring-white/20">PLP x ILO Mini Hackathon - Track 2</p>
            <h1 className="mt-5 text-4xl font-extrabold leading-tight tracking-tight text-white sm:text-5xl">
              Hire refugee talent in Kenya, legally and with confidence.
            </h1>
            <p className="mt-5 max-w-xl text-lg text-brand-100">
              Kenya's Refugees Act gives recognised refugees the right to work, but employers hesitate because the permits,
              tax and payroll rules feel unclear. The Copilot turns those rules into a clear, cited, step-by-step checklist.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              {user ? (
                <Link to="/dashboard" className="btn-sun !px-6 !py-3 text-base">Open my dashboard</Link>
              ) : (
                <>
                  <Link to="/register" className="btn-sun !px-6 !py-3 text-base">I'm hiring</Link>
                  <Link to="/register?role=refugee" className="btn !border !border-white/30 !px-6 !py-3 text-base text-white hover:bg-white/10">
                    I'm looking for work
                  </Link>
                </>
              )}
            </div>
            <p className="mt-4 text-sm text-brand-200">
              No account needed for the <Link to="/guides" className="font-semibold text-white underline">guides</Link> and the{' '}
              <Link to="/payroll" className="font-semibold text-white underline">payroll calculator</Link>.
            </p>
          </div>

          <div className="mx-auto w-full max-w-md -rotate-1 rounded-3xl bg-white p-6 text-slate-800 shadow-2xl">
            <div className="flex items-center justify-between">
              <p className="text-xs font-bold uppercase tracking-widest text-brand-700">Compliance check</p>
              <StatusBadge status="conditional" />
            </div>
            <p className="mt-4 text-lg font-bold">Dawit T. - Solar PV Technician</p>
            <ul className="mt-4 space-y-2 text-sm">
              {[
                [true, 'Refugee ID valid', 'Documents'],
                [true, 'Class M work permit issued', 'Work authorisation'],
                [true, 'Written contract signed (s.9)', 'Employment law'],
                [false, 'KRA PIN - before first payroll', 'Tax'],
                [false, 'Register with NSSF', 'Social security'],
              ].map(([done, title, cat]) => (
                <li key={title} className="flex items-center gap-3 rounded-xl bg-slate-50 px-3 py-2">
                  <span className={`grid h-5 w-5 place-items-center rounded text-[10px] font-bold ${done ? 'bg-emerald-600 text-white' : 'border-2 border-slate-300'}`}>
                    {done ? '✓' : ''}
                  </span>
                  <span className={`flex-1 ${done ? 'text-slate-400 line-through' : 'font-medium'}`}>{title}</span>
                  <span className="text-xs text-slate-400">{cat}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl py-16">
        <h2 className="text-center text-3xl font-extrabold tracking-tight">What the Copilot does</h2>
        <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map(([t, d]) => (
            <div key={t} className="card">
              <h3 className="font-bold">{t}</h3>
              <p className="mt-2 text-sm text-slate-600">{d}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="full-bleed bg-white px-4 py-16">
        <div className="mx-auto grid max-w-6xl gap-10 lg:grid-cols-2">
          <div>
            <h2 className="text-2xl font-extrabold tracking-tight">For employers</h2>
            <ol className="mt-4 space-y-3 text-slate-700">
              <li>1. Start a compliance check, or paste the candidate's readiness code to pre-fill it.</li>
              <li>2. Get a cited checklist split into <strong>before day one</strong>, <strong>before first payroll</strong> and <strong>ongoing</strong>.</li>
              <li>3. Tick steps off, add notes, print it, or translate it for the candidate.</li>
            </ol>
          </div>
          <div>
            <h2 className="text-2xl font-extrabold tracking-tight">For refugee professionals</h2>
            <ol className="mt-4 space-y-3 text-slate-700">
              <li>1. Track your documents: Refugee ID, Class M, KRA PIN, NSSF, SHA, mobile money.</li>
              <li>2. Get personal next steps and a work-readiness score.</li>
              <li>3. Share a readiness link with employers. It shows statuses only, never your document numbers.</li>
            </ol>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-6xl pb-8 pt-16">
        <div className="card flex flex-col gap-6 bg-brand-50 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="text-xl font-bold">SDG 8 Decent Work - SDG 10 Reduced Inequalities - SDG 16 Strong Institutions</h2>
            <p className="mt-1 text-sm text-slate-600">
              Rules checked on 26 Nov 2026, including the 2026 High Court ruling on refugee work permits. General information, not legal advice.
            </p>
          </div>
          <Link to={user ? '/dashboard' : '/register'} className="btn-primary shrink-0">{user ? 'Open dashboard' : 'Create a free account'}</Link>
        </div>
      </section>
    </div>
  )
}
