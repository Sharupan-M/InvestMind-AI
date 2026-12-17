import { Expandable } from '../ui.jsx'
import Evidence from './Evidence.jsx'
import { headlineOf } from './labels.js'

// One argument in point form: the short headline is always visible; the
// detail and the evidence open on click.
export default function Point({ headline, text, evidence, amountUnit, marker, label }) {
  return (
    <Expandable
      summary={
        <div className="flex gap-3">
          {marker}
          <div className="min-w-0">
            {label && <p className="text-[11px] font-medium text-slate-500">{label}</p>}
            <p className="text-sm font-medium leading-snug text-ink">{headlineOf(headline, text)}</p>
          </div>
        </div>
      }>
      <div className="space-y-3 pl-6">
        <p className="text-sm leading-relaxed text-slate-600">{text}</p>
        <Evidence metrics={evidence} amountUnit={amountUnit} />
      </div>
    </Expandable>
  )
}
