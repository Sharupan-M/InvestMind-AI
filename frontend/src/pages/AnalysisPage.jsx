import { useEffect, useRef, useState } from 'react'
import { useParams, useSearchParams } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import ReportView from '../components/analysis/ReportView.jsx'
import RunHistory from '../components/analysis/RunHistory.jsx'
import RunPanel from '../components/analysis/RunPanel.jsx'
import { ErrorMessage, Loading, NotFound } from '../components/Status.jsx'
import { Breadcrumbs } from '../components/ui.jsx'

const POLL_MS = 1500
const JOB_LOST = 'The server restarted during the analysis, so it was lost. Please run it again.'

// AI research for one company: run a new analysis and watch the agents
// work, browse saved runs, read the selected report. The selected run is
// kept in the address (?run=2), so a report can be bookmarked or shared.
export default function AnalysisPage() {
  const { ticker } = useParams()
  const TICKER = ticker.toUpperCase()
  const [searchParams, setSearchParams] = useSearchParams()

  const company = useApi(() => api.getCompany(ticker), [ticker])
  const history = useApi(() => api.listResearch(ticker), [ticker])
  // An analysis may already be running for this company, e.g. started
  // before the user went to another page. Pick its progress up again.
  const running = useApi(() => api.getCurrentJob(ticker), [ticker])

  // The newest state of the job followed on this page. Each job and error
  // remembers its company, because the user can switch companies while an
  // analysis runs (same page component, new ticker).
  const [job, setJob] = useState(null)
  const [startError, setStartError] = useState(null) // { ticker, error }
  const activeJob = job?.ticker === TICKER ? job : running.data ?? null

  // Show the run from the address, or else the newest one.
  const requested = Number(searchParams.get('run')) || null
  const selectedId = requested ?? history.data?.[0]?.id ?? null
  const selectRun = (id) => setSearchParams({ run: String(id) })

  // The polling below outlives renders, so it reads these through refs.
  const latest = useRef({})
  useEffect(() => {
    latest.current = {
      activeJob,
      onFinished(finished) {
        if (finished.ticker !== TICKER) return // the user has moved on
        history.reload()
        if (finished.run_id) setSearchParams({ run: String(finished.run_id) })
      },
    }
  })

  // While a job runs, ask the server for its progress every 1.5 seconds.
  const followId = activeJob?.status === 'running' ? activeJob.id : null
  useEffect(() => {
    if (!followId) return
    const timer = setInterval(async () => {
      try {
        const next = await api.getResearchJob(followId)
        setJob(next)
        if (next.status !== 'running') latest.current.onFinished(next)
      } catch (error) {
        // Jobs live in server memory; a restart forgets them.
        if (error.status === 404) setJob({ ...latest.current.activeJob, status: 'failed', error: JOB_LOST })
        // Other errors (e.g. a network blip): keep trying on the next tick.
      }
    }, POLL_MS)
    return () => clearInterval(timer)
  }, [followId])

  async function runAnalysis() {
    setStartError(null)
    try {
      setJob(await api.startResearchJob(ticker))
    } catch (error) {
      setStartError({ ticker: TICKER, error })
    }
  }

  if (company.error) return <ErrorMessage error={company.error} onRetry={company.reload} />

  return (
    <div className="space-y-8">
      <header className="space-y-4">
        <Breadcrumbs items={[
          { label: 'Companies', to: '/' },
          { label: TICKER, to: `/companies/${TICKER}` },
          { label: 'AI research' },
        ]} />
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
            AI research{company.data && <span className="text-slate-400"> · {company.data.name}</span>}
          </h1>
          <p className="mt-2 max-w-3xl text-sm leading-relaxed text-slate-500">
            A News Researcher gathers recent news, a Bull Analyst and a Bear Analyst argue from
            the calculated figures and the news, and a Judge weighs both cases. Every point cites
            what it uses, and Python checks it. Research, not investment advice.
          </p>
        </div>
      </header>

      <div className="grid gap-8 lg:grid-cols-[19rem_1fr]">
        <aside className="space-y-6">
          <RunPanel job={activeJob} onRun={runAnalysis}
            startError={startError?.ticker === TICKER ? startError.error : null} />
          <div className="rounded-xl bg-slate-100/70 p-2">
            <h2 className="px-2 pb-1 pt-2 text-xs font-semibold uppercase tracking-wider text-slate-500">Saved runs</h2>
            {history.error && <ErrorMessage error={history.error} onRetry={history.reload} />}
            {history.data
              ? <RunHistory runs={history.data} selectedId={selectedId} onSelect={selectRun} />
              : history.loading && <Loading />}
          </div>
        </aside>

        <section className="min-w-0">
          {selectedId ? <SavedReport id={selectedId} ticker={TICKER} /> : !history.loading && (
            <div className="rounded-xl border border-dashed border-slate-300 bg-white px-6 py-16 text-center">
              <p className="text-sm font-medium text-ink">
                {activeJob?.status === 'running' ? 'The agents are working' : 'No research yet'}
              </p>
              <p className="mt-1 text-sm text-slate-500">
                {activeJob?.status === 'running'
                  ? 'The report appears here when the Judge has finished.'
                  : "Run an analysis to see the Bull and Bear cases and the Judge's verdict."}
              </p>
            </div>
          )}
        </section>
      </div>
    </div>
  )
}

function SavedReport({ id, ticker }) {
  const { data, error, loading, reload } = useApi(() => api.getResearch(id), [id])
  if (loading) return <Loading text="Loading report…" />
  if (error) return <ErrorMessage error={error} onRetry={reload} />
  // A run id in the address could belong to another company (e.g. an
  // edited link); never show one company's report on another's page.
  const runTicker = data.report.judge.ticker
  if (runTicker.toUpperCase() !== ticker) {
    return (
      <NotFound title="Run not found"
        message={`Saved run ${id} belongs to ${runTicker}, not ${ticker}.`} />
    )
  }
  return <ReportView saved={data} />
}
