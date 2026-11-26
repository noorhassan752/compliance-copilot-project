/* The questions behind a compliance check. Used for new cases and for editing existing ones. */

export const DEFAULT_FACTS = {
  legal_status: 'recognised_refugee',
  eac_national: false,
  refugee_id: 'valid',
  class_m: 'none',
  class_m_expiry: null,
  kra_pin: false,
  nssf: false,
  sha: false,
  engagement: 'permanent',
  job_outside_registered_area: false,
  regulated_profession: false,
  monthly_gross: 0,
  payment_method: 'mobile_money',
  candidate_has_mobile_money: false,
  candidate_has_bank: false,
}

function Choice({ name, label, hint, value, options, onChange }) {
  return (
    <fieldset>
      <legend className="label">{label}</legend>
      {hint && <p className="-mt-1 mb-2 text-xs text-slate-500">{hint}</p>}
      <div className="flex flex-wrap gap-2">
        {options.map(([v, text]) => (
          <label key={String(v)}
            className={`cursor-pointer rounded-lg border px-3 py-2 text-sm ${value === v ? 'border-brand-500 bg-brand-50 font-semibold text-brand-800' : 'border-slate-300 bg-white hover:bg-slate-50'}`}>
            <input type="radio" name={name} className="sr-only" checked={value === v} onChange={() => onChange(v)} />
            {text}
          </label>
        ))}
      </div>
    </fieldset>
  )
}

const YES_NO = [[true, 'Yes'], [false, 'No']]

export default function CaseFactsForm({ value, onChange }) {
  const f = value
  const set = (key) => (v) => onChange({ ...f, [key]: v })
  const recognised = f.legal_status !== 'asylum_seeker'

  return (
    <div className="space-y-8">
      <section className="space-y-5">
        <h3 className="text-sm font-bold uppercase tracking-wide text-brand-700">1. Legal status & documents</h3>
        <Choice name="legal_status" label="What is the candidate's status in Kenya?" value={f.legal_status} onChange={set('legal_status')}
          options={[['recognised_refugee', 'Recognised refugee'], ['asylum_seeker', 'Asylum seeker (status pending)'], ['unsure', 'Not sure']]} />
        {recognised && (
          <>
            <Choice name="refugee_id" label="Refugee ID card" value={f.refugee_id} onChange={set('refugee_id')}
              options={[['valid', 'Valid'], ['expired', 'Expired'], ['none', 'Does not have one']]} />
            <Choice name="class_m" label="Class M work permit" value={f.class_m}
              onChange={(v) => onChange({ ...f, class_m: v, class_m_expiry: v === 'valid' ? f.class_m_expiry : null })}
              options={[['valid', 'Has a valid permit'], ['applied', 'Applied, waiting'], ['expired', 'Expired'], ['none', 'Not applied']]} />
            {f.class_m === 'valid' && (
              <div className="max-w-xs">
                <label className="label" htmlFor="expiry">Permit expiry date (optional)</label>
                <input id="expiry" type="date" className="input" value={f.class_m_expiry || ''}
                  onChange={(e) => set('class_m_expiry')(e.target.value || null)} />
              </div>
            )}
            <Choice name="eac" label="Is the candidate a citizen of an East African Community partner state?"
              hint="Burundi, DR Congo, Rwanda, Somalia, South Sudan, Tanzania or Uganda." value={f.eac_national}
              onChange={set('eac_national')} options={YES_NO} />
          </>
        )}
      </section>

      <section className="space-y-5">
        <h3 className="text-sm font-bold uppercase tracking-wide text-brand-700">2. The job</h3>
        <Choice name="engagement" label="Type of engagement" value={f.engagement} onChange={set('engagement')}
          options={[['permanent', 'Permanent'], ['fixed_term', 'Fixed-term (3+ months)'], ['short_term', 'Short-term (under 3 months)'], ['consultant', 'Consultant / freelancer']]} />
        <div className="max-w-xs">
          <label className="label" htmlFor="gross">Monthly gross salary (KSh)</label>
          <input id="gross" type="number" min="0" step="500" className="input" value={f.monthly_gross || ''}
            onChange={(e) => set('monthly_gross')(Math.max(0, Number(e.target.value) || 0))} placeholder="e.g. 45000" />
          <p className="mt-1 text-xs text-slate-500">Used to estimate statutory deductions and net pay.</p>
        </div>
        <Choice name="location" label="Is the job outside the area where the candidate is registered?"
          hint="e.g. candidate registered in Kakuma, job in Nairobi." value={f.job_outside_registered_area}
          onChange={set('job_outside_registered_area')} options={YES_NO} />
        <Choice name="regulated" label="Is it a regulated profession?" hint="Nursing, medicine, engineering, accounting, teaching, law..."
          value={f.regulated_profession} onChange={set('regulated_profession')} options={YES_NO} />
      </section>

      <section className="space-y-5">
        <h3 className="text-sm font-bold uppercase tracking-wide text-brand-700">3. Tax, social security & payments</h3>
        <div className="grid gap-5 sm:grid-cols-3">
          <Choice name="kra" label="Has a KRA PIN?" value={f.kra_pin} onChange={set('kra_pin')} options={YES_NO} />
          <Choice name="nssf" label="Registered with NSSF?" value={f.nssf} onChange={set('nssf')} options={YES_NO} />
          <Choice name="sha" label="Registered with SHA?" value={f.sha} onChange={set('sha')} options={YES_NO} />
        </div>
        <Choice name="pay" label="How will you pay the salary?" value={f.payment_method} onChange={set('payment_method')}
          options={[['mobile_money', 'Mobile money'], ['bank', 'Bank transfer'], ['cash', 'Cash']]} />
        {f.payment_method === 'mobile_money' && (
          <Choice name="mm" label="Does the candidate have mobile money registered in their own name?" value={f.candidate_has_mobile_money}
            onChange={set('candidate_has_mobile_money')} options={YES_NO} />
        )}
        {f.payment_method === 'bank' && (
          <Choice name="bank" label="Does the candidate have a bank account in their own name?" value={f.candidate_has_bank}
            onChange={set('candidate_has_bank')} options={YES_NO} />
        )}
      </section>
    </div>
  )
}
