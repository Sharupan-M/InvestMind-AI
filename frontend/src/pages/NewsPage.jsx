import { Link } from 'react-router'
import { api } from '../api/client.js'
import { useApi } from '../api/useApi.js'
import { NewsIcon } from '../components/icons.jsx'
import { NewsList } from '../components/news/NewsItems.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { Card, CardHeader } from '../components/ui.jsx'
import { formatDateTime } from '../utils/format.js'
import { useMarket } from '../api/useMarket.js'
import MarketNews from '../components/market/MarketNews.jsx'
import { RefreshButton } from '../components/market/MarketToday.jsx'

// The News page: the latest market news (searched by the Market Researcher
// at most every 6 hours), then what the News Researcher found during each
// company's latest analysis.
export default function NewsPage() {
  const { data, error, loading, reload } = useApi(() => api.listNews(), [])
  const { market, error: marketError, refresh } = useMarket()
  const brief = market?.brief

  return (
    <div className="space-y-8">
      <header className="max-w-3xl">
        <p className="text-xs font-semibold uppercase tracking-wider text-brand">News</p>
        <h1 className="mt-2 text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
          Colombo Stock Exchange news
        </h1>
        <p className="mt-2 text-sm leading-relaxed text-slate-500">
          Found by AI with Google Search. Every item links to its source. News is media
          reporting, not audited data: open the source before relying on it.
        </p>
      </header>

      <section className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="text-xl font-semibold tracking-tight text-ink">Latest market news</h2>
            <p className="mt-1 text-sm text-slate-500">
              {brief ? `Searched ${formatDateTime(brief.searched_at)}; refreshed automatically every 6 hours.`
                : 'The Colombo Stock Exchange, listed companies and the economy.'}
            </p>
          </div>
          <RefreshButton refreshing={market?.refreshing} onClick={refresh} />
        </div>
        {marketError && <ErrorMessage error={marketError} />}
        {market?.last_error && <p className="text-sm text-amber-700">Latest refresh failed: {market.last_error}</p>}
        {brief?.news.length > 0
          ? <MarketNews items={brief.news} />
          : market && <p className="text-sm text-slate-500">{market.refreshing ? 'Searching for the latest news…' : 'No market news yet.'}</p>}
      </section>

      <section className="space-y-4">
        <div>
          <h2 className="text-xl font-semibold tracking-tight text-ink">News by company</h2>
          <p className="mt-1 text-sm text-slate-500">Found by the News Researcher during each company's latest AI analysis.</p>
        </div>
      {loading && <Loading text="Loading news…" />}
      {error && <ErrorMessage error={error} onRetry={reload} />}
      {data && data.length === 0 && <EmptyNews />}
      {data && data.length > 0 && <NewsBoard entries={data} />}
      </section>
    </div>
  )
}

function NewsBoard({ entries }) {
  return (
    <div className="grid gap-6 lg:grid-cols-2 lg:items-start">
        {entries.map((entry) => {
          const items = entry.news.items.filter((i) => i.scope !== 'market')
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
                  ? <NewsList items={items} />
                  : <p className="text-sm text-slate-500">{entry.news.note ?? 'No company news in this search.'}</p>}
              </div>
            </Card>
          )
        })}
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
