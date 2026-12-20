import { formatCompactAmount } from '../../utils/chartData.js'
import { formatMetric, formatNewsDate } from '../../utils/format.js'
import { SourceLinks } from '../news/NewsItems.jsx'

// What a point cites: the Python-calculated metrics, shown with their real
// values (the AI wrote the text; these numbers come from the backend), and
// any news items, with links to their sources.
export default function Evidence({ metrics, news, amountUnit }) {
  return (
    <div className="space-y-3">
      <MetricEvidence metrics={metrics} amountUnit={amountUnit} />
      <NewsEvidence news={news} />
    </div>
  )
}

function NewsEvidence({ news }) {
  if (!news?.length) return null
  return (
    <div>
      <p className="text-xs font-medium text-slate-500">
        From the news <span className="font-normal text-slate-400">(media reports, not audited)</span>
      </p>
      <ul className="mt-1.5 space-y-2" aria-label="News evidence">
        {news.map((item) => (
          <li key={item.id} className="rounded-md bg-slate-50 px-3 py-2 ring-1 ring-inset ring-slate-200">
            <p className="text-xs text-slate-500">{formatNewsDate(item.date)}</p>
            <p className="text-sm text-slate-700">{item.text}</p>
            <div className="mt-1"><SourceLinks sources={item.sources} /></div>
          </li>
        ))}
      </ul>
    </div>
  )
}

function MetricEvidence({ metrics, amountUnit }) {
  if (!metrics?.length) return null
  return (
    <div>
      <p className="text-xs font-medium text-slate-500">
        Figures used <span className="font-normal text-slate-400">(calculated by Python)</span>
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
