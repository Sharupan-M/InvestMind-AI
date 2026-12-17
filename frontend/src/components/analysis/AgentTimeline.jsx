import { useEffect, useState } from 'react'
import {
  CheckIcon, CpuIcon, DatabaseIcon, GlobeIcon, ScaleIcon, Spinner, TrendDownIcon, TrendUpIcon, XIcon,
} from '../icons.jsx'

// Who does each step, as reported by the backend job.
const AVATAR = {
  metrics: { Icon: CpuIcon, className: 'bg-slate-100 text-slate-600' },
  news: { Icon: GlobeIcon, className: 'bg-brand/10 text-brand' },
  bull: { Icon: TrendUpIcon, className: 'bg-bull/10 text-bull' },
  bear: { Icon: TrendDownIcon, className: 'bg-bear/10 text-bear' },
  judge: { Icon: ScaleIcon, className: 'bg-ink/5 text-ink' },
  save: { Icon: DatabaseIcon, className: 'bg-slate-100 text-slate-600' },
}

// The live progress of an analysis job: every step is a real step on the
// server (no invented progress), with its result once it has finished.
export default function AgentTimeline({ job }) {
  const now = useNow(job.status === 'running')
  return (
    <ol className="relative space-y-4" aria-live="polite">
      {job.steps.map((step, i) => (
        <li key={step.key} className="relative flex gap-3">
          {i < job.steps.length - 1 && (
            <span className="absolute left-4 top-9 -bottom-4 w-px bg-slate-200" aria-hidden="true" />
          )}
          <StepAvatar step={step} />
          <div className={`min-w-0 flex-1 pt-0.5 ${step.status === 'pending' ? 'opacity-50' : ''}`}>
            <p className="flex items-baseline justify-between gap-2">
              <span className="text-sm font-semibold text-ink">{step.actor}</span>
              <span className="text-xs tabular-nums text-slate-400">{duration(step, now)}</span>
            </p>
            <p className="text-xs text-slate-500">
              {step.status === 'running' ? `${step.label}…` : step.detail ?? step.label}
            </p>
          </div>
        </li>
      ))}
    </ol>
  )
}

function StepAvatar({ step }) {
  const { Icon, className } = AVATAR[step.key]
  return (
    <span className="relative z-10 shrink-0">
      <span className={`flex h-8 w-8 items-center justify-center rounded-full ring-4 ring-white ${className} ${
        step.status === 'running' ? 'animate-pulse' : ''}`}>
        <Icon className="h-4 w-4" />
      </span>
      <StatusDot status={step.status} />
    </span>
  )
}

function StatusDot({ status }) {
  const base = 'absolute -bottom-0.5 -right-0.5 flex h-4 w-4 items-center justify-center rounded-full ring-2 ring-white'
  if (status === 'done') return <span className={`${base} bg-emerald-600 text-white`}><CheckIcon className="h-2.5 w-2.5" strokeWidth={3} /></span>
  if (status === 'failed') return <span className={`${base} bg-red-600 text-white`}><XIcon className="h-2.5 w-2.5" strokeWidth={3} /></span>
  if (status === 'running') return <span className={`${base} bg-white text-brand`}><Spinner className="h-3 w-3" /></span>
  return null
}

function duration(step, now) {
  if (!step.started_at) return ''
  const end = step.finished_at ? new Date(step.finished_at) : now
  const seconds = Math.max(0, Math.round((end - new Date(step.started_at)) / 1000))
  return seconds < 60 ? `${seconds}s` : `${Math.floor(seconds / 60)}m ${seconds % 60}s`
}

// The current time, updated every second while `ticking`.
function useNow(ticking) {
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    if (!ticking) return
    const timer = setInterval(() => setNow(new Date()), 1000)
    return () => clearInterval(timer)
  }, [ticking])
  return now
}
