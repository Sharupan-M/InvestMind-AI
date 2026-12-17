import { chartRows, comparablePeriods } from '../utils/chartData.js'
import MetricChart from './MetricChart.jsx'
import { KEY_METRICS } from './metricSets.js'
import { SectionTitle } from './ui.jsx'

export default function ChartsSection({ analysis }) {
  const { periods, excluded } = comparablePeriods(analysis.periods)
  if (periods.length === 0) return null

  const first = periods[0]
  const length = first.period_type === 'annual' ? 'full-year' : `${first.months}-month`

  return (
    <section>
      <SectionTitle id="trends" eyebrow="Trends" title="How the key measures moved"
        description={<>
          Showing the {length} periods, so each bar covers the same length of time.
          {excluded.length > 0 && (
            <> {excluded.map((p) => p.label).join(', ')}{' '}
              {excluded.length === 1 ? 'covers' : 'cover'} a different length and{' '}
              {excluded.length === 1 ? 'is' : 'are'} shown in the tables only.</>
          )}
        </>} />

      <div className="mt-4 grid gap-4 md:grid-cols-2">
        {KEY_METRICS[analysis.industry_type].map((key) => {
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
