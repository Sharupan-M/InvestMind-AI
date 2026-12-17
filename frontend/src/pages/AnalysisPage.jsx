import { useEffect, useRef, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import ReportView from '../components/analysis/ReportView.jsx'
import RunButton from '../components/analysis/RunButton.jsx'
import RunHistory from '../components/analysis/RunHistory.jsx'
import { ErrorMessage, Loading, NotFound } from '../components/Status.jsx'

// AI analysis for one company: run a new analysis, browse saved runs and
// read the selected report. The selected run is kept in the address
// (?run=2), so a report can be bookmarked or shared.
export default function AnalysisPage() {
  const { ticker } = useParams()
  const [searchParams, setSearchParams] = useSearchParams()
  // An analysis takes minutes, and the user may open another company's
  // analysis meanwhile (same page component, new ticker). So the running
  // state and any error remember which company they belong to.
  const [runningFor, setRunningFor] = useState(null)
  const [runError, setRunError] = useState(null) // { ticker, error }
  const currentTicker = useRef(ticker)
  useEffect(() => { currentTicker.current = ticker }, [ticker])
  const running = runningFor === ticker

  const company = useApi(() => api.getCompany(ticker), [ticker])
  const history = useApi(() => api.listResearch(ticker), [ticker])

  // Show the run from the address, or else the newest one.
  const requested = Number(searchParams.get('run')) || null
  const selectedId = requested ?? history.data?.[0]?.id ?? null
  const selectRun = (id) => setSearchParams({ run: String(id) })

  async function runAnalysis() {
    const runTicker = ticker
    setRunningFor(runTicker)
    setRunError(null)
    try {
      const saved = await api.runResearch(runTicker)
      // Only jump to the new report if the user is still on this company;
      // otherwise it simply appears in that company's saved runs.
      if (currentTicker.current === runTicker) {
        history.reload()
        selectRun(saved.id)
      }
    } catch (error) {
      setRunError({ ticker: runTicker, error })
    } finally {
      setRunningFor((current) => (current === runTicker ? null : current))
    }
  }

  if (company.error) return <ErrorMessage error={company.error} onRetry={company.reload} />

  return (
    <div>
      <Link to={`/companies/${ticker}`} className="text-sm text-emerald-700 hover:underline">
        ← {company.data?.name ?? ticker}
      </Link>
      <h1 className="mt-4 text-2xl font-semibold text-slate-900">AI analysis</h1>
      <p className="mt-1 max-w-3xl text-slate-600">
        A Bull Analyst and a Bear Analyst argue from the calculated figures, and a
        Judge weighs both cases. Every point must cite the figures it uses.
        This is research, not investment advice.
      </p>

      <div className="mt-6 grid gap-6 lg:grid-cols-[16rem_1fr]">
        <aside className="space-y-4">
          <RunButton running={running} onRun={runAnalysis} />
          {runError?.ticker === ticker && <ErrorMessage error={runError.error} />}
          <div>
            <h2 className="mb-2 text-sm font-semibold text-slate-700">Saved runs</h2>
            {history.error && <ErrorMessage error={history.error} onRetry={history.reload} />}
            {history.data
              ? <RunHistory runs={history.data} selectedId={selectedId} onSelect={selectRun} />
              : history.loading && <Loading />}
          </div>
        </aside>

        <section>
          {selectedId ? <SavedReport id={selectedId} ticker={ticker} /> : !history.loading && (
            <p className="rounded-xl border border-dashed border-slate-300 p-8 text-center text-slate-500">
              {running
                ? 'The analysis is running. The result will appear here when the Judge has finished.'
                : "Run an analysis to see the Bull and Bear cases and the Judge's verdict."}
            </p>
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
  if (runTicker.toUpperCase() !== ticker.toUpperCase()) {
    return (
      <NotFound title="Run not found"
        message={`Saved run ${id} belongs to ${runTicker}, not ${ticker}.`} />
    )
  }
  return <ReportView saved={data} />
}
