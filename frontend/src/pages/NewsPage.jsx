import { Link } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import { NewsIcon } from '../components/icons.jsx'
import { NewsList } from '../components/news/NewsItems.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { Card, CardHeader } from '../components/ui.jsx'
import { formatDateTime } from '../utils/format.js'

// News across the market: what the News Researcher found during each
// company's latest analysis. Market-wide items found for several companies
// are shown once.
export default function NewsPage() {
  const { data, error, loading, reload } = useApi(() => api.listNews(), [])

  return (
    <div className="space-y-8">
      <header className="max-w-3xl">
        <p className="text-xs font-semibold uppercase tracking-wider text-brand">News</p>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
          Colombo Stock Exchange news
        </h1>
        <p className="mt-2 text-sm leading-relaxed text-slate-500">
          Recent news found by the News Researcher (Gemini with Google Search) while each
          analysis ran. Every item links to its source. News is media reporting, not
          audited data, and can be out of date: run a new analysis for the latest.
        </p>
      </header>

      {loading && <Loading text="Loading news…" />}
      {error && <ErrorMessage error={error} onRetry={reload} />}
      {data && data.length === 0 && <EmptyNews />}
      {data && data.length > 0 && <NewsBoard entries={data} />}
    </div>
  )
}

function NewsBoard({ entries }) {
  const market = uniqueByText(entries.flatMap((e) => e.news.items.filter((i) => i.scope === 'market')))
    .sort(byDateDesc)

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_22rem] lg:items-start">
      <div className="space-y-6">
        {entries.map((entry) => {
          const items = entry.news.items.filter((i) => i.scope === 'company')
          return (
            <Card key={entry.ticker}>
              <CardHeader
                title={<Link to={`/companies/${entry.ticker}`} className="hover:text-brand">{entry.company_name}</Link>}
                description={`${entry.ticker} · searched ${formatDateTime(entry.news.searched_at)}`}
                action={
                  <Link to={`/companies/${entry.ticker}/analysis?run=${entry.run_id}`}
                    className="text-xs font-medium text-brand hover:underline">
                    Analysis #{entry.run_id}
                  </Link>
                } />
              <div className="px-6 py-4">
                {items.length > 0
                  ? <NewsList items={items} showScope={false} />
                  : <p className="text-sm text-slate-500">{entry.news.note ?? 'No company news in this search.'}</p>}
              </div>
            </Card>
          )
        })}
      </div>

      <Card className="lg:sticky lg:top-24">
        <CardHeader title="Market" description="The CSE as a whole" />
        <div className="px-6 py-4">
          {market.length > 0
            ? <NewsList items={market} showScope={false} />
            : <p className="text-sm text-slate-500">No market news in the latest searches.</p>}
        </div>
      </Card>
    </div>
  )
}

function EmptyNews() {
  return (
    <Card className="flex flex-col items-center px-6 py-12 text-center">
      <NewsIcon className="h-8 w-8 text-slate-300" />
      <p className="mt-3 font-medium text-ink">No news yet</p>
      <p className="mt-1 max-w-md text-sm text-slate-500">
        News is gathered when an AI analysis runs. Open a company, choose
        “Open AI research” and run a new analysis.
      </p>
      <Link to="/" className="mt-4 text-sm font-medium text-brand hover:underline">Choose a company</Link>
    </Card>
  )
}

function uniqueByText(items) {
  const seen = new Set()
  return items.filter((item) => {
    const key = item.text.toLowerCase()
    if (seen.has(key)) return false
    seen.add(key)
    return true
  })
}

// Newest first; undated items last.
function byDateDesc(a, b) {
  return (b.date ?? '').localeCompare(a.date ?? '')
}
