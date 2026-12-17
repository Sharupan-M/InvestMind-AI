import { Link } from 'react-router'
import { api } from '../../api/client.js'
import { useApi } from '../../api/useApi.js'
import { formatDateTime } from '../../utils/format.js'
import { Card, SectionTitle } from '../ui.jsx'
import { NewsList } from './NewsItems.jsx'

// The news found by this company's latest analysis. No web search happens
// here: news is only searched while an analysis runs.
export default function CompanyNews({ ticker }) {
  const { data, error, loading } = useApi(() => api.getCompanyNews(ticker), [ticker])
  const items = data?.news.items ?? []

  return (
    <section className="space-y-4">
      <SectionTitle id="news" eyebrow="Context" title="Latest news"
        description="Found by the News Researcher during the latest AI analysis. Media reports, not audited figures; open the source to read more." />
      <Card className="px-6 py-5">
        {loading && <p className="text-sm text-slate-500">Loading news…</p>}
        {error && <p className="text-sm text-slate-500">News could not be loaded: {error.message}</p>}
        {!loading && !error && !data && (
          <p className="text-sm text-slate-500">
            No news yet. <Link to={`/companies/${ticker}/analysis`} className="font-medium text-brand hover:underline">Run an AI analysis</Link>{' '}
            and the News Researcher will search for recent news.
          </p>
        )}
        {data && (
          <>
            <p className="mb-4 text-xs text-slate-500">
              Searched {formatDateTime(data.news.searched_at)} ·{' '}
              <Link to={`/companies/${ticker}/analysis?run=${data.run_id}`} className="text-brand hover:underline">
                from run #{data.run_id}
              </Link>
            </p>
            {items.length > 0 ? <NewsList items={items} /> : <p className="text-sm text-slate-500">{data.news.note}</p>}
          </>
        )}
      </Card>
    </section>
  )
}
