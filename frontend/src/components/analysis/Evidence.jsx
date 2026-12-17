import { formatCompactAmount } from '../../utils/chartData.js'
import { formatMetric } from '../../utils/format.js'

// The Python-calculated metrics a point cites, shown with their real values.
// The AI wrote the text; these numbers come from the backend, not the AI.
export default function Evidence({ metrics, amountUnit }) {
  if (!metrics?.length) return null
  return (
    <div>
      <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
        Evidence · calculated by Python
      </p>
      <ul className="mt-1.5 flex flex-wrap gap-1.5" aria-label="Evidence">
        {metrics.map((m) => (
          <li key={m.id} title={[m.formula, m.note].filter(Boolean).join('\n') || undefined}
            className="rounded-md bg-slate-50 px-2 py-1 text-xs text-slate-600 ring-1 ring-inset ring-slate-200">
            {m.label} · {m.period}{' '}
            <span className="font-semibold tabular-nums text-ink">
              {m.unit === 'lkr' ? formatCompactAmount(m.value, amountUnit) : formatMetric(m)}
            </span>
            {m.note && <span className="text-amber-600">*</span>}
          </li>
        ))}
      </ul>
    </div>
  )
}
