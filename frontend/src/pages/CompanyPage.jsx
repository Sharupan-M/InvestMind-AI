import { lazy, Suspense } from 'react'
import { Link, useParams } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import { DataStatusBadge, IndustryBadge } from '../components/Badges.jsx'
import DataQuality from '../components/DataQuality.jsx'
import MetricsTables from '../components/MetricsTable.jsx'
import SourcesList from '../components/SourcesList.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'

// The chart library is large, so it is downloaded only when a company page
// opens, not with the company list.
const ChartsSection = lazy(() => import('../components/ChartsSection.jsx'))

// One company: details, data limitations, Python-calculated metrics and
// the sources of every figure.
export default function CompanyPage() {
  const { ticker } = useParams()
  // Both requests start at the same time; the page waits for both.
  const { data, error, loading, reload } = useApi(
    () => Promise.all([api.getCompany(ticker), api.getMetrics(ticker)]),
    [ticker],
  )

  return (
    <div>
      <Link to="/" className="text-sm text-emerald-700 hover:underline">← All companies</Link>
      <div className="mt-4">
        {loading && <Loading text="Loading company…" />}
        {error && <ErrorMessage error={error} onRetry={reload} />}
        {data && <CompanyDetails company={data[0]} analysis={data[1]} />}
      </div>
    </div>
  )
}

function CompanyDetails({ company, analysis }) {
  return (
    <div className="space-y-8">
      <header>
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl font-semibold text-slate-900">{company.name}</h1>
          <IndustryBadge type={company.industry_type} />
          <DataStatusBadge status={company.data_status} />
        </div>
        <p className="mt-1 text-slate-500">
          {company.cse_symbol} · {company.sector} · amounts in {company.unit}
        </p>
        <Link to={`/companies/${company.ticker}/analysis`}
          className="mt-4 inline-flex rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-emerald-700">
          AI analysis →
        </Link>
        <p className="mt-4 max-w-3xl text-slate-700">
          {company.overview || (
            <span className="italic text-slate-400">No company overview has been written yet.</span>
          )}
        </p>
      </header>

      <DataQuality items={analysis.missing_information} />
      <Suspense fallback={<Loading text="Loading charts…" />}>
        <ChartsSection analysis={analysis} />
      </Suspense>
      <MetricsTables analysis={analysis} />
      <SourcesList periods={analysis.periods} />
    </div>
  )
}
