import { formatDate } from '../utils/format.js'
import { DocumentIcon } from './icons.jsx'
import { Card, SectionTitle } from './ui.jsx'

// Where every figure came from: one entry per period. The notes explain
// figures that were derived (e.g. two lines added together) or restated.
export default function SourcesList({ periods }) {
  return (
    <section className="space-y-4">
      <SectionTitle id="sources" eyebrow="Sources" title="Where every figure comes from"
        description="Check these documents before relying on any number." />
      <Card as="ol" className="divide-y divide-slate-100">
        {[...periods].reverse().map((period) => (
          <li key={period.label} className="p-6">
            <SourceEntry period={period} />
          </li>
        ))}
      </Card>
    </section>
  )
}

function SourceEntry({ period }) {
  const { source } = period
  const audit = {
    true: { text: 'Audited', className: 'text-emerald-700' },
    false: { text: 'Unaudited', className: 'text-amber-700' },
    null: { text: 'Audit status unknown', className: 'text-slate-500' },
  }[String(source.audited ?? null)]

  return (
    <div className="flex gap-4">
      <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-slate-500">
        <DocumentIcon className="h-4 w-4" />
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h3 className="font-semibold text-ink">{period.label}</h3>
          <span className="text-xs text-slate-500">
            {period.months} months to {formatDate(period.period_end)} ·{' '}
            <span className={`font-medium ${audit.className}`}>{audit.text}</span>
          </span>
        </div>
        <p className="mt-1 text-sm text-slate-700">
          {source.url
            ? <a href={source.url} target="_blank" rel="noreferrer" className="text-brand hover:underline">{source.document}</a>
            : source.document}
        </p>
        <dl className="mt-2 flex flex-wrap gap-x-6 gap-y-1 text-xs text-slate-500">
          {source.pages && <Item label="Pages" value={source.pages} />}
          {source.published_date && <Item label="Published" value={formatDate(source.published_date)} />}
          <Item label="Collected" value={formatDate(source.collected_date)} />
        </dl>
        {source.notes && (
          <p className="mt-3 rounded-lg bg-slate-50 px-3 py-2 text-xs leading-relaxed text-slate-600">
            <span className="font-medium text-slate-700">Notes: </span>{source.notes}
          </p>
        )}
      </div>
    </div>
  )
}

function Item({ label, value }) {
  return (
    <div className="flex gap-1">
      <dt>{label}:</dt>
      <dd className="text-slate-700">{value}</dd>
    </div>
  )
}
