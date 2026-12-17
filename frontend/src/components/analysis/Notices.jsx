import { AlertIcon } from '../icons.jsx'
import { Expandable } from '../ui.jsx'
import { headlineOf } from './labels.js'

// Problems Python found in the AI's text. Always visible: these are the
// reason the citation check exists.
export function Warnings({ items }) {
  if (!items?.length) return null
  return (
    <div className="flex gap-2.5 rounded-xl border border-amber-200 bg-amber-50/60 p-3 text-sm text-amber-900">
      <AlertIcon className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
      <ul className="space-y-1">
        {items.map((w) => <li key={w}>{w}</li>)}
      </ul>
    </div>
  )
}

// Points that failed the citation check, with the reasons. Collapsed, but
// the count is always shown so nothing is silently dropped.
export function RejectedPoints({ points, noun = 'point' }) {
  if (!points?.length) return null
  return (
    <Expandable className="rounded-xl border border-dashed border-slate-300 p-3"
      summary={
        <p className="flex items-center gap-2 text-sm text-slate-600">
          <AlertIcon className="h-4 w-4 text-amber-600" />
          {points.length} {noun}{points.length > 1 ? 's' : ''} rejected by the citation check
        </p>
      }>
      <ul className="space-y-3">
        {points.map((p) => (
          <li key={p.claim} className="text-sm">
            <p className="font-medium text-slate-500 line-through decoration-slate-300">
              {headlineOf(p.headline, p.claim)}
            </p>
            <p className="mt-1 text-xs text-amber-800">{p.reasons.join(' ')}</p>
          </li>
        ))}
      </ul>
    </Expandable>
  )
}
