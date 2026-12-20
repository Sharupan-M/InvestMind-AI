import { lazy, Suspense, useState } from 'react'
import { formatDateTime, formatNewsDate } from '../../utils/format.js'
import { Spinner } from '../icons.jsx'
import { SourceLinks } from '../news/NewsItems.jsx'
import { Card } from '../ui.jsx'

const IndexChart = lazy(() => import('./IndexChart.jsx'))
const INDICES = ['ASPI', 'S&P SL20']

// Home page card: the latest ASPI and S&P SL20 levels found by Google
// Search, with sources, and a chart that gains one real point per trading
// day the app has found. Nothing is estimated or filled in.
export default function MarketToday({ market, error, onRefresh }) {
  const [selected, setSelected] = useState('ASPI')
  const brief = market?.brief
  const readings = Object.fromEntries((brief?.indices ?? []).map((r) => [r.index, r]))
  const points = market?.history?.[selected] ?? []

  return (
    <Card className="p-6">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">Market today</p>
          <p className="mt-0.5 text-xs text-slate-500">
            {brief ? `Searched ${formatDateTime(brief.searched_at)} with Google Search` : 'Colombo Stock Exchange indices'}
          </p>
        </div>
        <RefreshButton refreshing={market?.refreshing} onClick={onRefresh} />
      </div>

      {error && <p className="mt-4 text-sm text-slate-500">Market data could not be loaded: {error.message}</p>}
      {!brief && market && (
        <p className="mt-4 text-sm text-slate-500">
          {market.refreshing ? 'Searching for today’s market data…' : market.last_error ?? 'No market data yet.'}
        </p>
      )}

      {brief && (
        <>
          <div className="mt-4 grid grid-cols-2 gap-3">
            {INDICES.map((name) => (
              <IndexTile key={name} name={name} reading={readings[name]}
                active={selected === name} onSelect={() => setSelected(name)} />
            ))}
          </div>

          <div className="mt-5">
            {points.length >= 2 ? (
              <Suspense fallback={<div className="h-40" />}><IndexChart points={points} /></Suspense>
            ) : (
              <p className="rounded-lg bg-slate-50 px-3 py-2.5 text-xs leading-relaxed text-slate-500">
                The {selected} chart grows by one point for each trading day the app finds a sourced
                closing level{points.length === 1 ? ` (first point: ${formatNewsDate(points[0].date)})` : ''}.
                No values are filled in.
              </p>
            )}
          </div>

          {readings[selected] && (
            <div className="mt-3 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-slate-500">
              Source: <SourceLinks sources={readings[selected].sources} />
            </div>
          )}
          {market.last_error && <p className="mt-2 text-xs text-amber-700">Latest refresh failed: {market.last_error}</p>}
        </>
      )}
    </Card>
  )
}

function IndexTile({ name, reading, active, onSelect }) {
  const change = reading?.change
  const sign = change > 0 ? '+' : ''
  return (
    <button type="button" onClick={onSelect} aria-pressed={active}
      className={`rounded-lg border px-3 py-2.5 text-left transition ${active ? 'border-brand/50 bg-brand/5' : 'border-slate-200 hover:bg-slate-50'}`}>
      <p className="text-xs font-medium text-slate-500">{name}</p>
      {reading ? (
        <>
          <p className="mt-0.5 text-lg font-semibold tabular-nums text-ink">
            {reading.value.toLocaleString('en-US', { maximumFractionDigits: 2 })}
          </p>
          <p className="text-xs tabular-nums text-slate-500">
            {change != null && <span className="font-medium text-slate-700">{change > 0 ? '▲' : change < 0 ? '▼' : ''} {sign}{change}</span>}
            {reading.change_percent != null && <span> ({sign}{reading.change_percent}%)</span>}
            <span>{change != null || reading.change_percent != null ? ' · ' : ''}{formatNewsDate(reading.date)}</span>
          </p>
        </>
      ) : (
        <p className="mt-1 text-xs text-slate-400">Not found in the latest search</p>
      )}
    </button>
  )
}

export function RefreshButton({ refreshing, onClick }) {
  return (
    <button type="button" onClick={onClick} disabled={refreshing}
      className="inline-flex shrink-0 items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-600 hover:text-ink disabled:cursor-wait disabled:text-slate-400">
      {refreshing ? <><Spinner className="h-3 w-3" /> Searching…</> : 'Refresh'}
    </button>
  )
}
