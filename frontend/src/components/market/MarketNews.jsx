import { formatNewsDate } from '../../utils/format.js'
import { TopicArt } from '../illustrations.jsx'
import { PublisherLogo, SourceLinks } from '../news/NewsItems.jsx'
import { TOPIC_LABEL } from '../news/topics.js'

// The latest market news as cards: a topic illustration, the publisher's
// logo, the date, the sentence and its source links.
export default function MarketNews({ items, limit }) {
  const shown = limit ? items.slice(0, limit) : items
  return (
    <ul className="grid gap-4 sm:grid-cols-2">
      {shown.map((item) => {
        const site = item.sources[0]?.domain
        return (
          <li key={item.id} className="flex gap-4 rounded-xl border border-slate-200/80 bg-white p-4">
            <TopicArt topic={item.topic} className="h-16 w-[72px] shrink-0" />
            <div className="min-w-0">
              <p className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
                <PublisherLogo domain={site} className="h-4 w-4" />
                <span className="font-medium text-slate-600">{site ?? 'Source'}</span>
                <span className="text-slate-300">·</span>
                <time dateTime={item.date ?? undefined}>{formatNewsDate(item.date)}</time>
                <span className="text-slate-300">·</span>
                <span>{TOPIC_LABEL[item.topic]}</span>
              </p>
              <p className="mt-1.5 text-sm font-medium leading-snug text-ink">{item.text}</p>
              <div className="mt-2"><SourceLinks sources={item.sources} /></div>
            </div>
          </li>
        )
      })}
    </ul>
  )
}
