import { useEffect, useState } from 'react'

// Starts a new analysis. The backend answers once, at the end (three Gemini
// calls, usually 1-2 minutes), so the progress shown is the elapsed time,
// not invented step-by-step progress.
export default function RunButton({ running, onRun }) {
  const [seconds, setSeconds] = useState(0)

  useEffect(() => {
    if (!running) return
    const started = Date.now()
    const timer = setInterval(() => setSeconds(Math.floor((Date.now() - started) / 1000)), 1000)
    return () => {
      clearInterval(timer)
      setSeconds(0)
    }
  }, [running])

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5">
      <button type="button" onClick={onRun} disabled={running}
        className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-emerald-700 disabled:cursor-not-allowed disabled:bg-slate-300">
        {running ? 'Analysis running…' : 'Run new analysis'}
      </button>
      {running ? (
        <div className="mt-3 text-sm text-slate-600" role="status">
          <p className="flex items-start gap-2">
            <span className="h-4 w-4 shrink-0 animate-spin rounded-full border-2 border-slate-300 border-t-emerald-600" />
            {seconds}s: the Bull Analyst, the Bear Analyst and then the Judge are working.
          </p>
          <p className="mt-1 text-xs text-slate-500">
            This usually takes 1–2 minutes, longer when Gemini is busy. Keep this page open.
          </p>
        </div>
      ) : (
        <p className="mt-3 text-xs text-slate-500">
          Makes three Gemini calls. Each run is saved, so you can come back to it later.
        </p>
      )}
    </div>
  )
}
