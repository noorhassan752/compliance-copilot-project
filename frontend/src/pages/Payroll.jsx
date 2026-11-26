import { useEffect, useState } from 'react'
import { Alert, Disclaimer, PageHeader } from '../components/ui'
import { api } from '../lib/api'
import { formatDate, ksh } from '../lib/constants'

export default function Payroll() {
  const [gross, setGross] = useState('50000')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const calculate = async (value) => {
    const n = Number(value)
    if (!Number.isFinite(n) || n < 0) return setError('Enter a valid monthly amount.')
    if (n > 10000000) return setError('Amount is too large.')
    setError('')
    try {
      setResult(await api('/api/payroll/calculate', { method: 'POST', body: { gross: n }, auth: false }))
    } catch (err) {
      setError(err.message)
    }
  }

  useEffect(() => { calculate('50000') }, [])

  const rows = result && [
    ['Gross monthly salary', result.gross, 'font-semibold'],
    [`NSSF - Tier I (6% up to KSh 9,000)`, -result.nssf_tier1],
    [`NSSF - Tier II (6% from 9,000 up to 108,000)`, -result.nssf_tier2],
    ['SHIF (2.75%, minimum KSh 300)', -result.shif],
    ['Affordable Housing Levy (1.5%)', -result.housing_levy],
    ['Taxable pay', result.taxable_pay, 'text-slate-500'],
    ['Tax on bands', -result.tax_before_relief, 'text-slate-500'],
    ['Personal relief', result.personal_relief, 'text-slate-500'],
    ['PAYE', -result.paye],
  ]

  return (
    <div className="mx-auto max-w-4xl">
      <PageHeader title="Payroll calculator" subtitle="Kenyan statutory deductions for a resident employee, 2026 rates. The same rules apply to refugee employees." />
      <form onSubmit={(e) => { e.preventDefault(); calculate(gross) }} className="card mb-6 flex flex-col gap-3 sm:flex-row sm:items-end">
        <div className="flex-1">
          <label className="label" htmlFor="gross">Monthly gross salary (KSh)</label>
          <input id="gross" type="number" min="0" step="100" className="input text-lg" value={gross} onChange={(e) => setGross(e.target.value)} />
        </div>
        <button className="btn-primary">Calculate</button>
      </form>
      <Alert onClose={() => setError('')}>{error}</Alert>

      {result && (
        <div className="grid gap-6 md:grid-cols-[1fr_300px]">
          <div className="card">
            <h2 className="font-bold">Employee payslip</h2>
            <dl className="mt-4 divide-y divide-slate-100 text-sm">
              {rows.map(([k, v, cls]) => (
                <div key={k} className={`flex justify-between py-2 ${cls || ''}`}><dt>{k}</dt><dd className="tabular-nums">{ksh(v)}</dd></div>
              ))}
              <div className="flex justify-between py-3 text-lg font-extrabold text-emerald-700"><dt>Net pay</dt><dd className="tabular-nums">{ksh(result.net_pay)}</dd></div>
            </dl>
          </div>
          <div className="space-y-6">
            <div className="card">
              <h2 className="font-bold">Employer cost</h2>
              <dl className="mt-3 space-y-1.5 text-sm">
                <div className="flex justify-between"><dt>Gross salary</dt><dd>{ksh(result.gross)}</dd></div>
                <div className="flex justify-between"><dt>NSSF (employer 6%)</dt><dd>{ksh(result.nssf_employer)}</dd></div>
                <div className="flex justify-between"><dt>Housing Levy (employer 1.5%)</dt><dd>{ksh(result.housing_levy_employer)}</dd></div>
                <div className="flex justify-between border-t border-slate-200 pt-2 font-bold"><dt>Total cost</dt><dd>{ksh(result.employer_total_cost)}</dd></div>
              </dl>
              <p className="mt-3 text-xs text-slate-500">Remit PAYE, NSSF, SHIF and the Housing Levy by the 9th of the following month.</p>
            </div>
            <div className="card text-sm">
              <p className="font-semibold">Sources (rates as of {formatDate(result.as_of)})</p>
              <ul className="mt-2 list-disc space-y-1 pl-5">
                {result.sources.map((s) => <li key={s.url}><a className="text-brand-700 underline" href={s.url} target="_blank" rel="noreferrer">{s.title}</a></li>)}
              </ul>
            </div>
          </div>
        </div>
      )}
      <Disclaimer className="mt-6" />
      <p className="mt-1 text-xs text-slate-500">Assumes no other benefits, allowances, pension or insurance reliefs. Non-resident employees do not get personal relief.</p>
    </div>
  )
}
