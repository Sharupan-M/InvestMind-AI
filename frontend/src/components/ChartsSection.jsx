import { chartRows, comparablePeriods } from '../utils/chartData.js'
import MetricChart from './MetricChart.jsx'

// Which four metrics to chart. Banks are judged on different measures
// (see backend financial_service.py), so they get their own set.
const CHARTS = {
  standard: ['revenue', 'net_profit', 'net_profit_margin', 'debt_to_equity'],
  bank: ['net_interest_income', 'net_profit', 'cost_to_income', 'loans_to_deposits'],
}

export default function ChartsSection({ analysis }) {
  const { periods, excluded } = comparablePeriods(analysis.periods)
  if (periods.length === 0) return null

  const first = periods[0]
  const length = first.period_type === 'annual' ? 'full-year' : `${first.months}-month`

  return (
    <section>
      <h2 className="text-xl font-semibold text-slate-900">Trends</h2>
      <p className="mt-1 text-sm text-slate-500">
        Showing the {length} periods, so each bar covers the same length of time.
        {excluded.length > 0 && (
          <> {excluded.map((p) => p.label).join(', ')}{' '}
            {excluded.length === 1 ? 'covers' : 'cover'} a different length and{' '}
            {excluded.length === 1 ? 'is' : 'are'} shown in the tables only.</>
        )}
      </p>

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        {CHARTS[analysis.industry_type].map((key) => {
          const rows = chartRows(analysis, key, periods)
          const sample = rows.find((r) => r.metric)?.metric
          if (!sample) return null
          return (
            <MetricChart key={key} title={sample.label} rows={rows} unit={sample.unit}
              amountUnit={analysis.amount_unit}
              note={['roe', 'roa'].includes(key) ? 'Not annualised for part-year periods' : null} />
          )
        })}
      </div>
    </section>
  )
}
