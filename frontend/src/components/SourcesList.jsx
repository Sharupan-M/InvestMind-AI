import { formatDate } from '../utils/format.js'

// Where every figure came from: one entry per period. The notes explain
// figures that were derived (e.g. two lines added together) or restated.
export default function SourcesList({ periods }) {
  return (
    <section>
      <h2 className="text-xl font-semibold text-slate-900">Sources</h2>
      <p className="mt-1 text-sm text-slate-500">
        Every figure above comes from these documents. Check them before relying on any number.
      </p>
      <ol className="mt-4 space-y-3">
        {[...periods].reverse().map((period) => (
          <li key={period.label} className="rounded-xl border border-slate-200 bg-white p-5">
            <SourceEntry period={period} />
          </li>
        ))}
      </ol>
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
    <>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h3 className="font-semibold text-slate-900">{period.label}</h3>
        <span className="text-sm text-slate-500">
          {period.months} months to {formatDate(period.period_end)} ·{' '}
          <span className={audit.className}>{audit.text}</span>
        </span>
      </div>

      <p className="mt-2 text-sm text-slate-800">
        {source.url
          ? <a href={source.url} target="_blank" rel="noreferrer" className="text-emerald-700 hover:underline">{source.document}</a>
          : source.document}
      </p>

      <dl className="mt-2 flex flex-wrap gap-x-6 gap-y-1 text-xs text-slate-500">
        {source.pages && <Item label="Pages" value={source.pages} />}
        {source.published_date && <Item label="Published" value={formatDate(source.published_date)} />}
        <Item label="Collected" value={formatDate(source.collected_date)} />
      </dl>

      {source.notes && (
        <p className="mt-3 rounded-lg bg-slate-50 p-3 text-sm text-slate-600">
          <span className="font-medium text-slate-700">Notes: </span>{source.notes}
        </p>
      )}
    </>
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
