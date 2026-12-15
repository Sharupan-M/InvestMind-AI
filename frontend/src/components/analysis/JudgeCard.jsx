import Evidence from './Evidence.jsx'
import { RejectedPoints, Warnings } from './Notices.jsx'
import { ROLE, VERDICT } from './labels.js'

const FAVOURS = {
  bull: { text: 'Supports Bull', marker: ROLE.bull.marker },
  bear: { text: 'Supports Bear', marker: ROLE.bear.marker },
  neither: { text: 'Neutral', marker: 'bg-slate-400' },
}

export default function JudgeCard({ judge, amountUnit }) {
  return (
    <article className="rounded-xl border-2 border-slate-300 bg-white p-6">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Judge's verdict</p>
      <h2 className="mt-1 text-xl font-semibold text-slate-900">{VERDICT[judge.verdict].long}</h2>

      <div className="mt-3 rounded-lg bg-slate-50 p-3 text-sm">
        <p>
          <span className="font-semibold text-slate-900">
            {judge.confidence[0].toUpperCase() + judge.confidence.slice(1)} confidence.
          </span>{' '}
          <span className="text-slate-700">{judge.confidence_explanation}</span>
        </p>
        {judge.confidence_adjustments.map((note) => (
          <p key={note} className="mt-2 text-xs text-slate-600">
            <span className="font-medium">Adjusted by the app:</span> {note}
          </p>
        ))}
      </div>

      <p className="mt-4 text-slate-800">{judge.summary}</p>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        {['bull', 'bear'].map((role) => (
          <div key={role} className="text-sm">
            <h3 className="flex items-center gap-2 font-medium text-slate-900">
              <span className={`h-2.5 w-2.5 rounded-full ${ROLE[role].marker}`} aria-hidden="true" />
              How the {role === 'bull' ? 'Bull' : 'Bear'} case holds up
            </h3>
            <p className="mt-1 text-slate-600">{role === 'bull' ? judge.bull_assessment : judge.bear_assessment}</p>
          </div>
        ))}
      </div>

      {judge.key_findings.length > 0 && (
        <div className="mt-6">
          <h3 className="font-semibold text-slate-900">Key findings</h3>
          <ol className="mt-2 space-y-4">
            {judge.key_findings.map((f) => (
              <li key={f.finding}>
                <span className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-500">
                  <span className={`h-2 w-2 rounded-full ${FAVOURS[f.favours].marker}`} aria-hidden="true" />
                  {FAVOURS[f.favours].text}
                </span>
                <p className="text-sm text-slate-800">{f.finding}</p>
                <Evidence metrics={f.evidence} amountUnit={amountUnit} />
              </li>
            ))}
          </ol>
        </div>
      )}

      {judge.open_questions.length > 0 && (
        <div className="mt-6">
          <h3 className="font-semibold text-slate-900">Open questions</h3>
          <p className="text-xs text-slate-500">Information not in the data that could change this assessment.</p>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-sm text-slate-700">
            {judge.open_questions.map((q) => <li key={q}>{q}</li>)}
          </ul>
        </div>
      )}

      <RejectedPoints points={judge.rejected_findings} what="finding" />
      <Warnings items={judge.warnings} />

      <p className="mt-6 border-t border-slate-200 pt-3 text-xs text-slate-500">
        The verdict says which case the data supports better. It is not a recommendation
        to buy, sell or hold.
      </p>
    </article>
  )
}
