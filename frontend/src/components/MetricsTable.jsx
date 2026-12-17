import { formatMetric } from '../utils/format.js'
import { Card, CardHeader, SectionTitle } from './ui.jsx'

// The backend sends a flat list of MetricResults ("roe@9M Sep 2026", ...).
// The page shows them as three tables: one row per metric, one column per
// period (oldest first).
const GROUPS = [
  {
    title: 'Reported figures',
    description: 'Copied from the company reports.',
    test: (m) => !m.formula,
  },
  {
    title: 'Ratios',
    description: 'Calculated by Python from the reported figures. Hover a value to see the formula.',
    test: (m) => m.formula && !m.key.endsWith('_growth'),
  },
  {
    title: 'Growth',
    description: 'Compared with the same period one year earlier.',
    test: (m) => m.key.endsWith('_growth'),
  },
]

export default function MetricsTables({ analysis }) {
  return (
    <section className="space-y-4">
      <SectionTitle id="financials" eyebrow="Financials" title="Financial figures"
        description="Reported figures, and the ratios and growth Python calculated from them." />
      {GROUPS.map((group) => {
        const metrics = analysis.metrics.filter(group.test)
        if (metrics.length === 0) return null
        return (
          <MetricsTable key={group.title} group={group} metrics={metrics}
            periods={analysis.periods} amountUnit={analysis.amount_unit} />
        )
      })}
      <p className="text-xs text-slate-500">
        — means the value could not be calculated; hover it to see why.
        <span className="text-amber-600"> *</span> marks a value with a note, e.g. ROE and ROA for
        part-year periods are not annualised.
      </p>
    </section>
  )
}

function MetricsTable({ group, metrics, periods, amountUnit }) {
  // Turn the flat list into rows: { key, label, byPeriod: { "9M Sep 2026": metric } }
  const rows = []
  for (const metric of metrics) {
    let row = rows.find((r) => r.key === metric.key)
    if (!row) {
      row = { key: metric.key, label: metric.label, unit: metric.unit, byPeriod: {} }
      rows.push(row)
    }
    row.byPeriod[metric.period] = metric
  }

  return (
    <Card className="overflow-hidden">
      <CardHeader title={group.title}
        description={group.description + (rows.some((r) => r.unit === 'lkr') ? ` Amounts in ${amountUnit}.` : '')} />
      {periods.length > 1 && (
        <p className="px-5 pt-2 text-xs text-slate-400 sm:hidden">Swipe sideways to see all periods →</p>
      )}
      <div className="overflow-x-auto">
        {/* table-fixed + a set width for the first column keeps the period
            columns lined up across all three tables. On phones the Metric
            column stays in place (sticky) while the numbers scroll. */}
        <table className="w-full min-w-xl table-fixed text-sm">
          <thead className="bg-slate-50/60 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th scope="col" className="sticky left-0 z-10 max-sm:shadow-[1px_0_0_var(--color-slate-200)] w-36 bg-slate-50 px-6 py-2.5 text-left font-medium sm:w-2/5">Metric</th>
              {periods.map((p) => (
                <th key={p.label} scope="col" className="px-6 py-2.5 text-right font-medium">
                  <div className="whitespace-nowrap text-slate-700 normal-case tracking-normal">{p.label}</div>
                  <div className="text-[11px] font-normal normal-case tracking-normal text-slate-400">
                    {p.months} months · {p.source.audited ? 'audited' : 'unaudited'}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {rows.map((row) => (
              <tr key={row.key} className="hover:bg-slate-50/60">
                <th scope="row" className="sticky left-0 z-10 max-sm:shadow-[1px_0_0_var(--color-slate-200)] bg-white px-6 py-2.5 text-left font-normal text-slate-700">
                  {row.label}
                </th>
                {periods.map((p) => (
                  <MetricCell key={p.label} metric={row.byPeriod[p.label]} />
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  )
}

function MetricCell({ metric }) {
  if (!metric) return <td className="px-6 py-2.5 text-right text-slate-300">—</td>

  const missing = metric.value === null
  // Hover text: why a value is missing, or how it was calculated.
  const hover = [metric.note, metric.formula].filter(Boolean).join('\n') || undefined

  return (
    <td title={hover}
      className={`whitespace-nowrap px-6 py-2.5 text-right tabular-nums ${
        missing ? 'cursor-help text-slate-400' : 'font-medium text-ink'
      } ${!missing && metric.formula ? 'cursor-help' : ''}`}>
      {metric.status === 'not_meaningful' ? 'n/m' : formatMetric(metric)}
      {!missing && metric.note && <span className="text-amber-600">*</span>}
    </td>
  )
}
