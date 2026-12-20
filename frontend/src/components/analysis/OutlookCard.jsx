import { AlertIcon } from '../icons.jsx'
import { Card } from '../ui.jsx'

const OUTLOOK = {
  buy: { label: 'Buy', arrow: '▲' },
  hold: { label: 'Hold', arrow: '■' },
  sell: { label: 'Sell', arrow: '▼' },
}

// The Judge's Buy / Hold / Sell outlook: an AI prediction from the saved
// figures and today's web search. Always shown with its disclaimer, and in
// neutral colours, so it never looks like a confident signal.
export default function OutlookCard({ judge }) {
  if (!judge.outlook) return null // older runs, or not enough evidence
  const outlook = OUTLOOK[judge.outlook]
  return (
    <Card>
      <div className="flex flex-wrap items-start justify-between gap-4 px-6 pt-5">
        <div>
          <h2 className="text-sm font-medium text-slate-500">AI outlook <span className="text-slate-400">(a prediction, not advice)</span></h2>
          <p className="mt-2 inline-flex items-center gap-2 rounded-lg border border-slate-300 px-3 py-1.5 text-lg font-semibold text-ink">
            <span className="text-xs text-slate-500" aria-hidden="true">{outlook.arrow}</span>{outlook.label}
          </p>
        </div>
        <p className="text-right text-xs text-slate-500">
          Confidence<br /><span className="text-sm font-medium capitalize text-ink">{judge.confidence}</span>
        </p>
      </div>
      <div className="space-y-4 px-6 py-5">
        {judge.outlook_reasoning && <p className="text-sm leading-relaxed text-slate-700">{judge.outlook_reasoning}</p>}
        {judge.before_investing?.length > 0 && (
          <div>
            <p className="text-sm font-medium text-ink">Check before acting on it</p>
            <ul className="mt-1.5 space-y-1">
              {judge.before_investing.map((item) => (
                <li key={item} className="flex gap-2 text-sm text-slate-600">
                  <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-slate-400" />{item}
                </li>
              ))}
            </ul>
          </div>
        )}
        <div className="flex gap-3 rounded-lg bg-amber-50 p-3 text-xs leading-relaxed text-amber-900">
          <AlertIcon className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
          <p>
            <strong className="font-semibold">Not investment advice.</strong> This outlook is an AI prediction
            from the saved company figures (often unaudited, part-year results) and a web search on the day
            of the analysis. It can be wrong and does not know your goals or situation. Do your own research
            and consult a licensed investment adviser before buying or selling shares.
          </p>
        </div>
      </div>
    </Card>
  )
}
