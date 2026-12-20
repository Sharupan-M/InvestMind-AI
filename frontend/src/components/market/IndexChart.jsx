import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { useIsDark } from '../../theme.js'
import { formatNewsDate } from '../../utils/format.js'

// The index level per trading day, one point for every day the app found a
// sourced closing value. One series, so one colour (the brand indigo,
// validated per theme); text stays in the text greys.
const COLORS = {
  light: { line: '#4f46e5', grid: '#eef2f7', text: '#64748b', dot: '#ffffff' },
  dark: { line: '#7c83f6', grid: '#1f2939', text: '#8e9bb0', dot: '#111827' },
}
const number = (v) => v.toLocaleString('en-US', { maximumFractionDigits: 2 })

export default function IndexChart({ points }) {
  const c = COLORS[useIsDark() ? 'dark' : 'light']
  return (
    <div className="h-40">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={points} margin={{ top: 8, right: 8, bottom: 0, left: 0 }}>
          <CartesianGrid vertical={false} stroke={c.grid} />
          <XAxis dataKey="date" tickLine={false} axisLine={{ stroke: c.grid }}
            tick={{ fill: c.text, fontSize: 11 }} minTickGap={24}
            tickFormatter={(d) => formatNewsDate(d).replace(/ \d{4}$/, '')} />
          <YAxis domain={['auto', 'auto']} tickLine={false} axisLine={false} width={56}
            tick={{ fill: c.text, fontSize: 11 }} tickFormatter={number} />
          <Tooltip cursor={{ stroke: c.grid, strokeWidth: 2 }} content={<PointTooltip />} />
          <Line dataKey="value" stroke={c.line} strokeWidth={2} isAnimationActive={false}
            dot={{ r: 4, fill: c.line, stroke: c.dot, strokeWidth: 2 }}
            activeDot={{ r: 5, fill: c.line, stroke: c.dot, strokeWidth: 2 }} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

function PointTooltip({ active, payload }) {
  if (!active || !payload?.length) return null
  const point = payload[0].payload
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-xs shadow-sm">
      <p className="text-slate-500">{formatNewsDate(point.date)}</p>
      <p className="font-semibold tabular-nums text-ink">{number(point.value)}</p>
    </div>
  )
}
