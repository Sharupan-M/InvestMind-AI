import { useState } from 'react'
import { formatNewsDate } from '../../utils/format.js'
import { ExternalLinkIcon } from '../icons.jsx'

// News found by the News Researcher (Gemini with Google Search). Every item
// was kept only because Google returned a source page for it, and the
// source links are always shown, so readers can check the original.

// Only open real web addresses (never "javascript:" or similar).
const isWebLink = (uri) => /^https?:\/\//i.test(uri ?? '')

function publisher(source) {
  return source.domain || source.title || 'Source'
}

export function SourceLinks({ sources }) {
  const links = sources.filter((s) => isWebLink(s.uri))
  if (!links.length) return null
  return (
    <span className="flex flex-wrap gap-x-3 gap-y-1">
      {links.map((s) => (
        <a key={s.uri} href={s.uri} target="_blank" rel="noopener noreferrer"
          title={s.title || undefined}
          className="inline-flex items-center gap-1.5 text-xs font-medium text-brand hover:underline">
          <PublisherLogo domain={s.domain} className="h-3.5 w-3.5" />
          {publisher(s)} <ExternalLinkIcon className="h-3 w-3" />
        </a>
      ))}
    </span>
  )
}

// The news site's small logo (its favicon, via Google's public favicon
// service), or its first letter if there is none.
export function PublisherLogo({ domain, className = 'h-5 w-5' }) {
  const [failed, setFailed] = useState(false)
  const name = (domain ?? '').replace(/^www\./, '')
  if (!name || failed) {
    return (
      <span className={`flex shrink-0 items-center justify-center rounded bg-slate-100 text-[10px] font-bold uppercase text-slate-500 ${className}`}>
        {name.charAt(0) || '?'}
      </span>
    )
  }
  return (
    <img src={`https://www.google.com/s2/favicons?domain=${encodeURIComponent(name)}&sz=64`}
      alt="" loading="lazy" onError={() => setFailed(true)}
      className={`shrink-0 rounded bg-white object-contain ${className}`} />
  )
}

const SCOPE = {
  company: { label: 'Company', className: 'bg-slate-100 text-slate-600' },
  valuation: { label: 'Market data', className: 'bg-amber-50 text-amber-800' },
  market: { label: 'Market', className: 'bg-indigo-50 text-indigo-700' },
}

// A list of news items: date, scope, the sentence and its sources.
export function NewsList({ items, showScope = true }) {
  return (
    <ul className="divide-y divide-slate-100">
      {items.map((item) => (
        <li key={item.id} className="py-3 first:pt-0 last:pb-0">
          <p className="flex flex-wrap items-center gap-2 text-xs text-slate-500">
            <time dateTime={item.date ?? undefined}>{formatNewsDate(item.date)}</time>
            {showScope && (
              <span className={`rounded px-1.5 py-px text-[10px] font-semibold uppercase tracking-wide ${SCOPE[item.scope].className}`}>
                {SCOPE[item.scope].label}
              </span>
            )}
          </p>
          <p className="mt-1 text-sm leading-snug text-ink">{item.text}</p>
          <div className="mt-1.5"><SourceLinks sources={item.sources} /></div>
        </li>
      ))}
    </ul>
  )
}
