import { formatCompactAmount } from '../../utils/chartData.js'
import { formatMetric } from '../../utils/format.js'

// The Python-calculated metrics a point cites, shown with their real values.
// The AI wrote the claim; these numbers come from the backend, not the AI.
export default function Evidence({ metrics, amountUnit }) {
  if (!metrics?.length) return null
  return (
    <ul className="mt-2 flex flex-wrap gap-1.5" aria-label="Evidence">
      {metrics.map((m) => (
        <li key={m.id} title={[m.formula, m.note].filter(Boolean).join('\n') || undefined}
          className="rounded-md bg-slate-100 px-2 py-0.5 text-xs text-slate-600">
          {m.label} · {m.period}:{' '}
          <span className="font-semibold text-slate-900 tabular-nums">
            {m.unit === 'lkr' ? formatCompactAmount(m.value, amountUnit) : formatMetric(m)}
          </span>
          {m.note && <span className="text-amber-600">*</span>}
        </li>
      ))}
    </ul>
  )
}
