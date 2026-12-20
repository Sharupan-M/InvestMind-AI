import { Link, useNavigate } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import { DataStatusBadge, IndustryBadge } from '../components/Badges.jsx'
import { ArrowRightIcon, ChevronRightIcon } from '../components/icons.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { Card } from '../components/ui.jsx'
import { VERDICT } from '../components/analysis/labels.js'
import { formatDateTime } from '../utils/format.js'
import { useMarket } from '../api/useMarket.js'
import heroImage from '../assets/hero-market.jpg'
import MarketNews from '../components/market/MarketNews.jsx'
import MarketToday from '../components/market/MarketToday.jsx'

// Home page: what the product does, then every company in one table.
export default function CompaniesPage() {
  const { data: companies, error, loading, reload } = useApi(() => api.listCompanies(), [])
  const { market, error: marketError, refresh } = useMarket()

  return (
    <div className="space-y-10">
      <Hero />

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
        <h2 className="text-xl font-semibold tracking-tight text-ink">Companies</h2>

        <div className="mt-4">
          {loading && <Loading text="Loading companies…" />}
          {error && <ErrorMessage error={error} onRetry={reload} />}
          {companies?.length === 0 && (
            <p className="text-sm text-slate-500">No companies yet. Add a data file in backend/datasets/companies/.</p>
          )}
          {companies?.length > 0 && <CompanyTable companies={companies} />}
        </div>
        <p className="mt-4 text-sm text-slate-500">
          Each analysis runs a news search, a Bull and a Bear analyst, and a Judge.
          Python checks every figure they quote.{' '}
          <Link to="/about" className="font-medium text-slate-700 underline underline-offset-4 hover:text-ink">How it works</Link>
        </p>
      </section>
    </div>
  )
}

// The hero sits on a photo. Its colours are fixed (not theme colours), because
// the photo looks the same in light and dark mode.
function Hero() {
  return (
    <section className="relative overflow-hidden rounded-xl bg-[#0b1220]">
      <img src={heroImage} alt="" aria-hidden="true"
        className="absolute inset-0 h-full w-full object-cover object-right" />
      {/* Darker on the left, so the text stays readable over the photo. */}
      <div className="absolute inset-0 bg-gradient-to-r from-[#0b1220] via-[#0b1220]/85 to-[#0b1220]/20" />
      <div className="relative max-w-2xl px-6 py-14 sm:px-10 sm:py-20">
        <h1 className="text-3xl font-semibold tracking-tight text-[#ffffff] sm:text-4xl">
          Research on Colombo Stock Exchange companies
        </h1>
        <p className="mt-4 max-w-xl text-base leading-relaxed text-[#cbd5e1]">
          Figures from each company's published reports, ratios worked out in Python,
          and an AI debate between a bull and a bear case that you can check point by
          point against the numbers.
        </p>
        <div className="mt-7 flex flex-wrap items-center gap-5">
          <a href="#companies"
            className="inline-flex items-center gap-2 rounded-lg bg-[#ffffff] px-4 py-2 text-sm font-medium text-[#0b1220] shadow-sm hover:bg-[#e2e8f0]">
            See the companies <ArrowRightIcon className="h-4 w-4" />
          </a>
          <Link to="/about" className="text-sm font-medium text-[#e2e8f0] underline-offset-4 hover:text-[#ffffff] hover:underline">
            How the analysis works
          </Link>
        </div>
      </div>
    </section>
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
