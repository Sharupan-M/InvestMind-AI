import { formatDateTime } from '../../utils/format.js'
import { VERDICT } from './labels.js'

// The saved runs for one company, newest first. Clicking one shows it.
export default function RunHistory({ runs, selectedId, onSelect }) {
  if (!runs.length) {
    return <p className="px-1 text-sm text-slate-500">No analysis has been run for this company yet.</p>
  }
  return (
    <ol className="space-y-1">
      {runs.map((run) => {
        const selected = run.id === selectedId
        return (
          <li key={run.id}>
            <button type="button" onClick={() => onSelect(run.id)} aria-current={selected}
              className={`w-full rounded-lg px-3 py-2 text-left text-sm transition ${
                selected ? 'bg-white shadow-sm ring-1 ring-slate-200' : 'hover:bg-white/70'
              }`}>
              <span className="flex items-center justify-between gap-2">
                <span className={`font-medium ${selected ? 'text-ink' : 'text-slate-700'}`}>
                  {VERDICT[run.verdict].short}
                </span>
                <span className="text-xs tabular-nums text-slate-400">#{run.id}</span>
              </span>
              <span className="block text-xs text-slate-500">
                {formatDateTime(run.created_at)} · {run.confidence}
              </span>
            </button>
          </li>
        )
      })}
    </ol>
  )
}
