import { formatDateTime } from '../../utils/format.js'
import { VERDICT } from './verdict.js'

// The saved runs for one company, newest first. Clicking one shows it.
export default function RunHistory({ runs, selectedId, onSelect }) {
  if (!runs.length) {
    return <p className="text-sm text-slate-500">No analysis has been run for this company yet.</p>
  }
  return (
    <ol className="space-y-2">
      {runs.map((run) => {
        const selected = run.id === selectedId
        return (
          <li key={run.id}>
            <button type="button" onClick={() => onSelect(run.id)} aria-current={selected}
              className={`w-full rounded-lg border px-3 py-2 text-left text-sm transition ${
                selected
                  ? 'border-emerald-400 bg-emerald-50'
                  : 'border-slate-200 bg-white hover:border-slate-300'
              }`}>
              <span className="block font-medium text-slate-900">{VERDICT[run.verdict].short}</span>
              <span className="block text-xs text-slate-500">
                {formatDateTime(run.created_at)} · {run.confidence} confidence
              </span>
            </button>
          </li>
        )
      })}
    </ol>
  )
}
