import { ErrorMessage } from '../Status.jsx'
import { Button, Card } from '../ui.jsx'
import { Spinner } from '../icons.jsx'
import AgentTimeline from './AgentTimeline.jsx'

// Start a new analysis and follow it live.
export default function RunPanel({ job, startError, onRun }) {
  const running = job?.status === 'running'
  return (
    <Card className="p-5">
      <h2 className="text-[15px] font-semibold text-ink">New analysis</h2>
      <p className="mt-1 text-xs leading-relaxed text-slate-500">
        Three AI agents work in turn. Usually 1–4 minutes; you can leave this page and come back.
      </p>
      <Button className="mt-4 w-full" onClick={onRun} disabled={running}>
        {running ? <><Spinner className="h-4 w-4" /> Agents working…</> : 'Run new analysis'}
      </Button>

      {startError && <div className="mt-4"><ErrorMessage error={startError} /></div>}

      {job && (
        <div className="mt-5 border-t border-slate-100 pt-5">
          <AgentTimeline job={job} />
          {job.status === 'failed' && (
            <p className="mt-4 rounded-lg bg-red-50 p-3 text-xs text-red-800" role="alert">{job.error}</p>
          )}
          {job.status === 'done' && (
            <p className="mt-4 text-xs font-medium text-emerald-700">Report ready: saved as run #{job.run_id}.</p>
          )}
        </div>
      )}
    </Card>
  )
}
