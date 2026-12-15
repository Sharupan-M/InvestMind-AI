import { Link } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import { DataStatusBadge, IndustryBadge } from '../components/Badges.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'

// Home page: one card per company, from GET /api/companies.
export default function CompaniesPage() {
  const { data: companies, error, loading, reload } = useApi(() => api.listCompanies(), [])

  return (
    <div>
      <h1 className="text-2xl font-semibold text-slate-900">Companies</h1>
      <p className="mt-1 text-slate-600">
        Colombo Stock Exchange companies with manually collected financial data.
        Choose one to see its figures and run the AI analysis.
      </p>

      <div className="mt-6">
        {loading && <Loading text="Loading companies…" />}
        {error && <ErrorMessage error={error} onRetry={reload} />}
        {companies?.length === 0 && (
          <p className="text-slate-500">No companies yet. Add a data file in backend/datasets/companies/.</p>
        )}
        {companies?.length > 0 && (
          <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {companies.map((company) => (
              <li key={company.ticker}>
                <CompanyCard company={company} />
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  )
}

function CompanyCard({ company }) {
  return (
    <Link to={`/companies/${company.ticker}`}
      className="block h-full rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-emerald-300 hover:shadow-md">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-sm font-semibold tracking-wide text-emerald-700">{company.ticker}</p>
          <h2 className="mt-0.5 font-semibold text-slate-900">{company.name}</h2>
        </div>
        <IndustryBadge type={company.industry_type} />
      </div>

      <p className="mt-1 text-sm text-slate-500">{company.sector}</p>

      <div className="mt-4 flex flex-wrap items-center justify-between gap-2 text-sm">
        <span className="text-slate-600">
          {company.latest_period
            ? <>Latest: <strong className="whitespace-nowrap font-medium">{company.latest_period}</strong></>
            : 'No periods yet'}
          {company.period_count > 0 && (
            <span className="whitespace-nowrap text-slate-400"> · {company.period_count} periods</span>
          )}
        </span>
        <DataStatusBadge status={company.data_status} />
      </div>
    </Link>
  )
}
