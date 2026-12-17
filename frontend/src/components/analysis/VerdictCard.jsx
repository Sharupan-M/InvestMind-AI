import { ScaleIcon } from '../icons.jsx'
import { Card, Expandable } from '../ui.jsx'
import { RejectedPoints, Warnings } from './Notices.jsx'
import Point from './Point.jsx'
import { FAVOURS, VERDICT } from './labels.js'

const LEVELS = ['low', 'medium', 'high']

// The Judge's decision at a glance: verdict, confidence, a few takeaways.
// The full reasoning is one click away.
export function VerdictCard({ judge }) {
  return (
    <Card className="overflow-hidden">
      <div className="border-b border-slate-100 bg-gradient-to-b from-slate-50/80 to-white px-6 py-5">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-slate-500">
              <ScaleIcon className="h-4 w-4 text-ink" /> Judge's verdict
            </p>
            <h2 className="mt-2 text-xl font-semibold tracking-tight text-ink">{VERDICT[judge.verdict].long}</h2>
          </div>
          <ConfidenceMeter level={judge.confidence} />
        </div>
      </div>

      <div className="space-y-5 px-6 py-5">
        {judge.takeaways?.length > 0 ? (
          <ul className="space-y-2.5">
            {judge.takeaways.map((t) => (
              // Neutral bullets: a tick would suggest "good", but takeaways
              // cover risks too.
              <li key={t} className="flex gap-3 text-[15px] leading-snug text-slate-800">
                <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-sm bg-brand" />{t}
              </li>
            ))}
          </ul>
        ) : (
          // Runs saved before takeaways existed: the summary instead.
          <p className="text-[15px] leading-relaxed text-slate-800">{judge.summary}</p>
        )}

        {judge.confidence_adjustments?.length > 0 && (
          <div className="rounded-xl bg-slate-50 p-3 text-sm text-slate-600">
            <span className="font-medium text-ink">Confidence adjusted by the app: </span>
            {judge.confidence_adjustments.join(' ')}
          </div>
        )}
        <Warnings items={judge.warnings} />

        <Expandable className="border-t border-slate-100 pt-4"
          summary={<p className="text-sm font-medium text-brand">Read the full reasoning</p>}>
          <div className="space-y-4 text-sm leading-relaxed text-slate-600">
            {judge.takeaways?.length > 0 && <p>{judge.summary}</p>}
            <Reason title="Why this confidence">{judge.confidence_explanation}</Reason>
            <div className="grid gap-4 md:grid-cols-2">
              <Reason title="How the Bull case holds up" marker="bg-bull">{judge.bull_assessment}</Reason>
              <Reason title="How the Bear case holds up" marker="bg-bear">{judge.bear_assessment}</Reason>
            </div>
          </div>
        </Expandable>
      </div>
    </Card>
  )
}

function Reason({ title, marker, children }) {
  return (
    <div>
      <p className="flex items-center gap-2 font-medium text-ink">
        {marker && <span className={`h-2 w-2 rounded-full ${marker}`} />}{title}
      </p>
      <p className="mt-1">{children}</p>
    </div>
  )
}

// Three bars, filled up to the level, plus the word: never colour alone.
function ConfidenceMeter({ level }) {
  const filled = LEVELS.indexOf(level) + 1
  return (
    <div className="sm:text-right" title="Capped by data quality: draft, unaudited or part-year data cannot give high confidence">
      <p className="text-xs text-slate-500">Confidence</p>
      <div className="mt-1 flex items-center gap-2 sm:justify-end">
        <span className="flex gap-1" aria-hidden="true">
          {LEVELS.map((l, i) => (
            <span key={l} className={`h-2 w-6 rounded-full ${i < filled ? 'bg-ink' : 'bg-slate-200'}`} />
          ))}
        </span>
        <span className="text-sm font-semibold capitalize text-ink">{level}</span>
      </div>
    </div>
  )
}

// The facts that decided the verdict, each a short bullet that opens.
export function KeyFindings({ judge, amountUnit }) {
  if (!judge.key_findings.length && !judge.rejected_findings?.length) return null
  return (
    <Card className="p-6">
      <h2 className="text-[15px] font-semibold text-ink">Key findings</h2>
      <p className="mt-0.5 text-sm text-slate-500">Click a finding to see the detail and the figures behind it.</p>
      <ul className="mt-4 divide-y divide-slate-100">
        {judge.key_findings.map((f) => (
          <li key={f.finding} className="py-3 first:pt-0 last:pb-0">
            <Point headline={f.headline} text={f.finding} evidence={f.evidence} news={f.news} amountUnit={amountUnit}
              label={FAVOURS[f.favours].label}
              marker={<span className={`mt-1.5 h-2.5 w-2.5 shrink-0 rounded-full ${FAVOURS[f.favours].marker}`} />} />
          </li>
        ))}
      </ul>
      {judge.rejected_findings?.length > 0 && (
        <div className="mt-4"><RejectedPoints points={judge.rejected_findings} noun="finding" /></div>
      )}
    </Card>
  )
}

export function OpenQuestions({ questions }) {
  if (!questions?.length) return null
  return (
    <Card className="p-6">
      <h2 className="text-[15px] font-semibold text-ink">Open questions</h2>
      <p className="mt-0.5 text-sm text-slate-500">Information not in the data that could change this view.</p>
      <ul className="mt-3 space-y-2 text-sm text-slate-700">
        {questions.map((q) => (
          <li key={q} className="flex gap-2.5">
            <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-slate-400" />{q}
          </li>
        ))}
      </ul>
    </Card>
  )
}
