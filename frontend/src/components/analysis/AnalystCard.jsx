import Evidence from './Evidence.jsx'
import { ROLE } from './labels.js'
import { RejectedPoints, Warnings } from './Notices.jsx'

export default function AnalystCard({ report, amountUnit }) {
  const role = ROLE[report.role]
  return (
    <article className="rounded-xl border border-slate-200 bg-white p-5">
      <header className="flex items-center gap-2">
        <span className={`h-3 w-3 rounded-full ${role.marker}`} aria-hidden="true" />
        <h3 className="font-semibold text-slate-900">{role.name}</h3>
        <span className="text-sm text-slate-500">· {role.tagline}</span>
      </header>

      <p className="mt-3 text-sm text-slate-700">{report.summary}</p>

      {report.points.length > 0 ? (
        <ol className="mt-4 space-y-4">
          {report.points.map((point, i) => (
            <li key={point.claim} className="flex gap-3">
              <span className="mt-0.5 text-sm font-semibold text-slate-400">{i + 1}.</span>
              <div>
                <p className="text-sm text-slate-800">{point.claim}</p>
                <Evidence metrics={point.evidence} amountUnit={amountUnit} />
              </div>
            </li>
          ))}
        </ol>
      ) : (
        <p className="mt-4 text-sm italic text-slate-500">No point passed the citation check.</p>
      )}

      {report.caveats.length > 0 && (
        <div className="mt-4">
          <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-500">Caveats</h4>
          <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-slate-600">
            {report.caveats.map((c) => <li key={c}>{c}</li>)}
          </ul>
        </div>
      )}

      <RejectedPoints points={report.rejected_points} />
      <Warnings items={report.warnings} />
    </article>
  )
}
