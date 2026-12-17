import { formatCompactAmount } from '../utils/chartData.js'
import { formatMetric } from '../utils/format.js'
import { TrendDownIcon, TrendUpIcon } from './icons.jsx'
import { KEY_METRICS } from './metricSets.js'

// The latest value of the four headline measures. Nothing is calculated
// here: growth comes from the backend; for ratios the previous comparable
// period's value is shown next to the latest, for the reader to compare.
export default function KeyFigures({ analysis }) {
  const latest = analysis.periods.at(-1)
  if (!latest) return null
  // The same length of period one step earlier, e.g. 9M Sep 2025 for 9M Sep 2026.
  const previous = analysis.periods
    .filter((p) => p.months === latest.months && p.period_type === latest.period_type
      && p.period_end < latest.period_end)
    .at(-1)
  const find = (key, period) =>
    period && analysis.metrics.find((m) => m.key === key && m.period === period.label)

  return (
    <div className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border border-slate-200/80 bg-slate-200/80 lg:grid-cols-4">
      {KEY_METRICS[analysis.industry_type].map((key) => {
        const metric = find(key, latest)
        if (!metric) return null
        const growth = find(`${key}_growth`, latest)
        const before = metric.unit !== 'lkr' ? find(key, previous) : null
        return (
          <div key={key} className="bg-white p-5">
            <p className="text-xs font-medium text-slate-500">{metric.label}</p>
            <p className="mt-2 text-2xl font-semibold tracking-tight tabular-nums text-ink">
              {format(metric, analysis.amount_unit)}
            </p>
            <p className="mt-1 text-xs text-slate-500">{latest.label}</p>
            <Comparison growth={growth} before={before} previous={previous} />
          </div>
        )
      })}
    </div>
  )
}

function Comparison({ growth, before, previous }) {
  if (growth?.value != null) {
    const Icon = growth.value >= 0 ? TrendUpIcon : TrendDownIcon
    return (
      <p className="mt-3 flex items-center gap-1.5 whitespace-nowrap text-xs text-slate-600"
        title={`${growth.label}: compared with the same period one year earlier`}>
        <Icon className="h-3.5 w-3.5 shrink-0 text-slate-500" />
        <span className="font-medium tabular-nums text-ink">
          {growth.value > 0 ? '+' : ''}{formatMetric(growth)}
        </span>
        year on year
      </p>
    )
  }
  if (before?.value != null) {
    return (
      <p className="mt-3 text-xs text-slate-600">
        <span className="font-medium tabular-nums text-ink">{formatMetric(before)}</span> in {previous.label}
      </p>
    )
  }
  return <p className="mt-3 text-xs text-slate-400">No earlier comparable period</p>
}

function format(metric, amountUnit) {
  if (metric.value == null) return 'n/a'
  return metric.unit === 'lkr' ? formatCompactAmount(metric.value, amountUnit) : formatMetric(metric)
}
