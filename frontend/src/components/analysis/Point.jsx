import { Expandable } from '../ui.jsx'
import Evidence from './Evidence.jsx'
import { headlineOf } from './labels.js'

// One argument in point form: the short headline is always visible; the
// detail and the evidence open on click.
export default function Point({ headline, text, evidence, news, amountUnit, marker, label }) {
  return (
    <Expandable
      summary={
        <div className="flex gap-3">
          {marker}
          <div className="min-w-0">
            {label && <p className="text-[11px] font-medium text-slate-500">{label}</p>}
            <p className="text-sm font-medium leading-snug text-ink">
              {headlineOf(headline, text)}
              {news?.length > 0 && (
                // News is labelled, so it is never mistaken for audited figures.
                <span className="ml-2 inline-flex translate-y-[-1px] items-center rounded bg-indigo-50 px-1.5 py-px align-middle text-[10px] font-semibold uppercase tracking-wide text-indigo-700">
                  News
                </span>
              )}
            </p>
          </div>
        </div>
      }>
      <div className="space-y-3 pl-6">
        <p className="text-sm leading-relaxed text-slate-600">{text}</p>
        <Evidence metrics={evidence} news={news} amountUnit={amountUnit} />
      </div>
    </Expandable>
  )
}
