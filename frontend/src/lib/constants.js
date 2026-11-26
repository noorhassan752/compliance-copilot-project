// Shared labels used across pages.

export const LANGUAGES = [
  ['en', 'English'],
  ['sw', 'Kiswahili'],
  ['so', 'Soomaali'],
  ['ar', 'العربية'],
  ['fr', 'Français'],
]

export const DOCS = [
  ['refugee_id', 'Refugee ID card', 'Issued by the Department of Refugee Services (DRS).', true],
  ['class_m', 'Class M work permit', 'Free permit from the Directorate of Immigration Services (eFNS).', true],
  ['kra_pin', 'KRA PIN', 'Tax number from KRA iTax.', false],
  ['sha', 'SHA registration', 'Social Health Authority (SHIF health cover).', false],
  ['nssf', 'NSSF registration', 'National Social Security Fund (pension).', false],
  ['sim_mobile_money', 'SIM & mobile money in my own name', 'Registered with my Refugee ID.', false],
  ['bank_account', 'Bank account', 'In my own name.', false],
  ['qualifications', 'Qualifications recognised / licence', 'Only if your profession is regulated.', false],
]

export const DOC_STATUS = [
  ['have', 'I have it'],
  ['applied', 'Applied / waiting'],
  ['expired', 'Expired'],
  ['none', "Don't have it"],
  ['not_needed', 'Not needed'],
]

export const CASE_STATUS = {
  blocked: { label: 'Not ready to start', classes: 'bg-red-50 text-red-800 ring-1 ring-red-200', dot: 'bg-red-500' },
  conditional: { label: 'Can start - finish before first payroll', classes: 'bg-amber-50 text-amber-900 ring-1 ring-amber-200', dot: 'bg-amber-500' },
  ready: { label: 'Compliant', classes: 'bg-emerald-50 text-emerald-800 ring-1 ring-emerald-200', dot: 'bg-emerald-500' },
}

export const TIMING = {
  before_start: { label: 'Before the first day of work', hint: 'Blockers - the person should not start until these are done.' },
  before_first_payroll: { label: 'Before the first payroll', hint: 'They can start, but finish these before paying the first salary.' },
  ongoing: { label: 'Ongoing obligations', hint: 'Good practice and monthly duties.' },
  info: { label: 'Good to know', hint: 'Context - no action required to be compliant.' },
}

export const OWNER = {
  employer: 'Employer',
  candidate: 'Candidate',
  both: 'Employer + candidate',
}

export function ksh(n) {
  return `KSh ${Number(n || 0).toLocaleString('en-KE', { maximumFractionDigits: 2, minimumFractionDigits: 0 })}`
}

export function formatDate(value) {
  if (!value) return ''
  const iso = /^\d{4}-\d{2}-\d{2}$/.test(value) ? `${value}T00:00:00` : /[zZ]|[+-]\d\d:\d\d$/.test(value) ? value : `${value}Z`
  return new Date(iso).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })
}
