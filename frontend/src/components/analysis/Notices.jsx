// Things the checks caught. Shown, never hidden: a reader should know when
// the AI cited something that does not exist or used doubtful wording.

export function Warnings({ items }) {
  if (!items?.length) return null
  return (
    <div className="mt-4 rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900" role="note">
      <p className="font-medium">Flagged by the automatic checks</p>
      <ul className="mt-1 list-disc pl-5">
        {items.map((w) => <li key={w}>{w}</li>)}
      </ul>
    </div>
  )
}

export function RejectedPoints({ points, what = 'point' }) {
  if (!points?.length) return null
  return (
    <details className="mt-4 rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm">
      <summary className="cursor-pointer font-medium text-slate-700">
        {points.length} {what}{points.length > 1 ? 's' : ''} rejected by the citation check
      </summary>
      <ul className="mt-2 space-y-2">
        {points.map((p) => (
          <li key={p.claim}>
            <p className="text-slate-500 line-through">{p.claim}</p>
            <p className="text-xs text-red-700">{p.reasons.join(' ')}</p>
          </li>
        ))}
      </ul>
    </details>
  )
}
