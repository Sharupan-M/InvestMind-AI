import { Card, Expandable } from '../ui.jsx'
import { RejectedPoints, Warnings } from './Notices.jsx'
import Point from './Point.jsx'
import { ROLE } from './labels.js'

// One analyst's case in point form: a one-line summary, then numbered
// bullets that open to show the detail and the figures behind them.
export default function CaseCard({ report, amountUnit }) {
  const role = ROLE[report.role]
  return (
    <Card className="flex flex-col">
      <div className="border-b border-slate-100 px-6 py-4">
        <p className="flex items-center gap-2">
          <span className={`h-2.5 w-2.5 rounded-full ${role.marker}`} />
          <span className="text-[15px] font-semibold text-ink">{role.name}</span>
          <span className="text-sm text-slate-400">· {role.tagline}</span>
        </p>
        <p className="mt-2 text-sm leading-relaxed text-slate-600">{report.summary}</p>
      </div>

      <div className="flex-1 space-y-4 px-6 py-4">
        {report.points.length > 0 ? (
          <ol className="divide-y divide-slate-100">
            {report.points.map((point, i) => (
              <li key={point.claim} className="py-3 first:pt-0 last:pb-0">
                <Point headline={point.headline} text={point.claim} evidence={point.evidence} news={point.news}
                  amountUnit={amountUnit}
                  marker={<span className={`mt-px w-4 shrink-0 text-sm font-semibold tabular-nums ${role.text}`}>{i + 1}</span>} />
              </li>
            ))}
          </ol>
        ) : (
          <p className="text-sm text-slate-500">No point passed the citation check.</p>
        )}
        <RejectedPoints points={report.rejected_points} />
        <Warnings items={report.warnings} />
      </div>

      {report.caveats?.length > 0 && (
        <Expandable className="border-t border-slate-100 px-6 py-3"
          summary={<p className="text-sm text-slate-500">Caveats the analyst noted ({report.caveats.length})</p>}>
          <ul className="space-y-1.5 text-sm text-slate-600">
            {report.caveats.map((c) => (
              <li key={c} className="flex gap-2.5"><span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-slate-400" />{c}</li>
            ))}
          </ul>
        </Expandable>
      )}
    </Card>
  )
}
