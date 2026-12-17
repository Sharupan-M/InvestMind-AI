import { lazy, Suspense } from 'react'
import { useParams } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import { DataStatusBadge, IndustryBadge } from '../components/Badges.jsx'
import DataQuality from '../components/DataQuality.jsx'
import { ArrowRightIcon } from '../components/icons.jsx'
import KeyFigures from '../components/KeyFigures.jsx'
import MetricsTables from '../components/MetricsTable.jsx'
import CompanyNews from '../components/news/CompanyNews.jsx'
import SourcesList from '../components/SourcesList.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { Breadcrumbs, ButtonLink, Card } from '../components/ui.jsx'

// The chart library is large, so it is downloaded only when a company page
// opens, not with the company list.
const ChartsSection = lazy(() => import('../components/ChartsSection.jsx'))

// One company: details, data notes, Python-calculated metrics and the
// sources of every figure.
export default function CompanyPage() {
  const { ticker } = useParams()
  // Both requests start at the same time; the page waits for both.
  const { data, error, loading, reload } = useApi(
    () => Promise.all([api.getCompany(ticker), api.getMetrics(ticker)]),
    [ticker],
  )

  if (loading) return <Loading text="Loading company…" />
  if (error) return <ErrorMessage error={error} onRetry={reload} />
  return <CompanyDetails company={data[0]} analysis={data[1]} />
}

const SECTIONS = [
  ['#trends', 'Trends'],
  ['#financials', 'Financials'],
  ['#news', 'News'],
  ['#sources', 'Sources'],
]

function CompanyDetails({ company, analysis }) {
  return (
    <div className="space-y-10">
      <header className="space-y-6">
        <Breadcrumbs items={[{ label: 'Companies', to: '/' }, { label: company.ticker }]} />

        <div className="flex flex-wrap items-start justify-between gap-6">
          <div className="flex items-start gap-4">
            <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl bg-ink text-sm font-bold text-white">
              {company.ticker}
            </span>
            <div>
              <h1 className="text-2xl font-semibold tracking-tight text-ink sm:text-3xl">{company.name}</h1>
              <div className="mt-2 flex flex-wrap items-center gap-2 text-sm text-slate-500">
                <span>{company.cse_symbol}</span>
                <span className="text-slate-300">·</span>
                <span>{company.sector}</span>
                <span className="text-slate-300">·</span>
                <span>Amounts in {company.unit}</span>
                <IndustryBadge type={company.industry_type} />
                <DataStatusBadge status={company.data_status} />
              </div>
            </div>
          </div>
          <ButtonLink to={`/companies/${company.ticker}/analysis`}>
            Open AI research <ArrowRightIcon className="h-4 w-4" />
          </ButtonLink>
        </div>

        <nav aria-label="Sections" className="flex gap-1 border-b border-slate-200">
          {SECTIONS.map(([href, label]) => (
            <a key={href} href={href}
              className="-mb-px border-b-2 border-transparent px-3 py-2 text-sm text-slate-500 hover:border-slate-300 hover:text-ink">
              {label}
            </a>
          ))}
        </nav>
      </header>

      <div className="grid gap-6 lg:grid-cols-[1fr_1.6fr]">
        <Card className="p-6">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">About</p>
          <p className="mt-2 text-sm leading-relaxed text-slate-700">
            {company.overview || (
              <span className="italic text-slate-400">No company overview has been written yet.</span>
            )}
          </p>
        </Card>
        <KeyFigures analysis={analysis} />
      </div>

      <DataQuality items={analysis.missing_information} />
      <Suspense fallback={<Loading text="Loading charts…" />}>
        <ChartsSection analysis={analysis} />
      </Suspense>
      <MetricsTables analysis={analysis} />
      <CompanyNews ticker={company.ticker} />
      <SourcesList periods={analysis.periods} />
    </div>
  )
}
