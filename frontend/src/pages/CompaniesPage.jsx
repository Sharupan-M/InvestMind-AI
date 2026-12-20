import { Link, useNavigate } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import { DataStatusBadge, IndustryBadge } from '../components/Badges.jsx'
import { ArrowRightIcon, ChevronRightIcon, GlobeIcon, ScaleIcon, ShieldCheckIcon } from '../components/icons.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { Card } from '../components/ui.jsx'
import { ROLE, VERDICT } from '../components/analysis/labels.js'
import { formatDateTime } from '../utils/format.js'
import { useMarket } from '../api/useMarket.js'
import { MarketIllustration } from '../components/illustrations.jsx'
import MarketNews from '../components/market/MarketNews.jsx'
import MarketToday from '../components/market/MarketToday.jsx'

// Home page: what the product does, then every company in one table.
export default function CompaniesPage() {
  const { data: companies, error, loading, reload } = useApi(() => api.listCompanies(), [])
  const { market, error: marketError, refresh } = useMarket()

  return (
    <div className="space-y-10">
      <Hero companies={companies} />

      <section className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.4fr)] lg:items-start">
        <MarketToday market={market} error={marketError} onRefresh={refresh} />
        <div>
          <div className="flex items-end justify-between gap-3">
            <h2 className="text-xl font-semibold tracking-tight text-ink">Latest CSE news</h2>
            <Link to="/news" className="inline-flex items-center gap-1 text-sm font-medium text-brand hover:underline">
              All news <ArrowRightIcon className="h-3.5 w-3.5" />
            </Link>
          </div>
          <div className="mt-4">
            {market?.brief?.news.length > 0
              ? <MarketNews items={market.brief.news} limit={4} />
              : <p className="text-sm text-slate-500">{market?.refreshing ? 'Searching for the latest news…' : 'No market news yet.'}</p>}
          </div>
        </div>
      </section>

      <section id="companies" className="scroll-mt-24">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="text-xl font-semibold tracking-tight text-ink">Companies</h2>
            <p className="mt-1 text-sm text-slate-500">
              Choose a company to see its figures and the AI research.
            </p>
          </div>
        </div>

        <div className="mt-4">
          {loading && <Loading text="Loading companies…" />}
          {error && <ErrorMessage error={error} onRetry={reload} />}
          {companies?.length === 0 && (
            <p className="text-sm text-slate-500">No companies yet. Add a data file in backend/datasets/companies/.</p>
          )}
          {companies?.length > 0 && <CompanyTable companies={companies} />}
        </div>
      </section>

      <AgentsCard />
    </div>
  )
}

function Hero({ companies }) {
  // Real numbers from the data, not marketing copy.
  const periods = companies?.reduce((sum, c) => sum + c.period_count, 0)
  const stats = companies ? [
    { value: companies.length, label: 'CSE companies' },
    { value: periods, label: 'reporting periods' },
    { value: 4, label: 'AI agents per analysis' },
  ] : []

  return (
    <section className="grid gap-8 lg:grid-cols-[1.25fr_1fr] lg:items-center">
      <div>
        <p className="inline-flex items-center gap-2 rounded-full border border-slate-200 bg-white px-3 py-1 text-xs font-medium text-slate-600">
          <span className="h-1.5 w-1.5 rounded-full bg-brand" />
          Colombo Stock Exchange · AI research
        </p>
        <h1 className="mt-4 text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
          Evidence-first research on listed companies
        </h1>
        <p className="mt-4 max-w-xl text-base leading-relaxed text-slate-600">
          Python calculates every ratio from the published reports. AI agents
          gather recent news, debate the numbers, and every claim they make is
          checked against the figures and sources it cites.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <a href="#companies"
            className="inline-flex items-center gap-2 rounded-lg bg-ink px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-slate-800">
            Browse companies <ArrowRightIcon className="h-4 w-4" />
          </a>
          <Link to="/about"
            className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-ink shadow-sm hover:bg-slate-50">
            How it works
          </Link>
        </div>
        {stats.length > 0 && (
          <dl className="mt-8 grid max-w-lg grid-cols-3 gap-4 border-t border-slate-200 pt-6">
            {stats.map((s) => (
              <div key={s.label}>
                <dt className="text-xs text-slate-500">{s.label}</dt>
                <dd className="mt-1 text-2xl font-semibold tabular-nums text-ink">{s.value}</dd>
              </div>
            ))}
          </dl>
        )}
      </div>

      <MarketIllustration className="hidden w-full max-w-lg justify-self-end drop-shadow-sm lg:block" />
    </section>
  )
}

// The agents and the checks around them, at a glance.
function AgentsCard() {
  const agents = [
    { ...ROLE.bull, text: 'Builds the strongest honest case for the company.' },
    { ...ROLE.bear, text: 'Builds the strongest honest case against it.' },
  ]
  return (
    <Card className="p-6">
      <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">The research team</p>
      <ul className="mt-4 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
        <li className="flex gap-3">
          <GlobeIcon className="mt-0.5 h-4 w-4 shrink-0 text-brand" />
          <div>
            <p className="text-sm font-semibold text-ink">News Researcher</p>
            <p className="text-sm text-slate-500">Finds recent company and market news with Google Search, always with a source.</p>
          </div>
        </li>
        {agents.map((a) => (
          <li key={a.name} className="flex gap-3">
            <span className={`mt-1 h-2.5 w-2.5 shrink-0 rounded-full ${a.marker}`} />
            <div>
              <p className="text-sm font-semibold text-ink">{a.name}</p>
              <p className="text-sm text-slate-500">{a.text}</p>
            </div>
          </li>
        ))}
        <li className="flex gap-3">
          <ScaleIcon className="mt-0.5 h-4 w-4 shrink-0 text-ink" />
          <div>
            <p className="text-sm font-semibold text-ink">Judge</p>
            <p className="text-sm text-slate-500">
              Weighs both cases, says which the data supports better, and gives a Buy / Hold / Sell outlook with a disclaimer.
            </p>
          </div>
        </li>
      </ul>
      <div className="mt-5 flex gap-3 rounded-xl bg-slate-50 p-4">
        <ShieldCheckIcon className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
        <p className="text-sm text-slate-600">
          Python rejects any point that cites an unknown figure or quotes a number
          that doesn't match the data.
        </p>
      </div>
    </Card>
  )
}

function CompanyTable({ companies }) {
  return (
    <Card className="overflow-hidden">
      <table className="w-full text-sm">
        <thead className="border-b border-slate-100 bg-slate-50/60 text-left text-xs font-medium uppercase tracking-wide text-slate-500">
          <tr>
            <th scope="col" className="px-4 py-3 sm:px-6">Company</th>
            <th scope="col" className="hidden px-6 py-3 md:table-cell">Sector</th>
            <th scope="col" className="hidden px-6 py-3 sm:table-cell">Latest period</th>
            <th scope="col" className="hidden px-6 py-3 lg:table-cell">Data</th>
            <th scope="col" className="px-4 py-3 sm:px-6">Latest AI verdict</th>
            <th scope="col" className="hidden w-10 px-4 py-3 sm:table-cell"><span className="sr-only">Open</span></th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {companies.map((c) => <CompanyRow key={c.ticker} company={c} />)}
        </tbody>
      </table>
    </Card>
  )
}

function CompanyRow({ company }) {
  const navigate = useNavigate()
  const to = `/companies/${company.ticker}`
  return (
    // The whole row is clickable; the name is also a real link for
    // keyboard and screen-reader users.
    <tr onClick={() => navigate(to)} className="group cursor-pointer transition hover:bg-slate-50/80">
      <td className="px-4 py-4 sm:px-6">
        <div className="flex items-center gap-3">
          <span className="hidden h-9 w-9 shrink-0 sm:flex items-center justify-center rounded-lg bg-slate-100 text-[11px] font-bold text-slate-600">
            {company.ticker}
          </span>
          <div className="min-w-0">
            <Link to={to} onClick={(e) => e.stopPropagation()}
              className="block font-semibold text-ink hover:text-brand">
              {company.name}
            </Link>
            <span className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
              {company.cse_symbol} <IndustryBadge type={company.industry_type} />
            </span>
          </div>
        </div>
      </td>
      <td className="hidden px-6 py-4 text-slate-600 md:table-cell">{company.sector}</td>
      <td className="hidden px-6 py-4 sm:table-cell">
        <span className="font-medium text-ink">{company.latest_period ?? '—'}</span>
        <span className="block text-xs text-slate-500">{company.period_count} periods</span>
      </td>
      <td className="hidden px-6 py-4 lg:table-cell"><DataStatusBadge status={company.data_status} /></td>
      <td className="px-4 py-4 sm:px-6"><LatestVerdict ticker={company.ticker} /></td>
      <td className="hidden px-4 py-4 text-slate-300 group-hover:text-slate-500 sm:table-cell">
        <ChevronRightIcon className="h-4 w-4" />
      </td>
    </tr>
  )
}

const VERDICT_DOT = {
  bull_case_stronger: 'bg-bull',
  bear_case_stronger: 'bg-bear',
  balanced: 'bg-slate-400',
  insufficient_evidence: 'bg-slate-300',
}

function LatestVerdict({ ticker }) {
  const { data: runs } = useApi(() => api.listResearch(ticker), [ticker])
  if (!runs) return <span className="text-xs text-slate-300">…</span>
  const latest = runs[0]
  if (!latest) return <span className="text-xs text-slate-400">Not analysed yet</span>
  return (
    <span className="block">
      <span className="flex items-center gap-2 font-medium text-ink">
        <span className={`h-2 w-2 rounded-full ${VERDICT_DOT[latest.verdict]}`} />
        {VERDICT[latest.verdict].short}
      </span>
      <span className="block text-xs text-slate-500">
        {latest.confidence} confidence · {formatDateTime(latest.created_at)}
      </span>
    </span>
  )
}
