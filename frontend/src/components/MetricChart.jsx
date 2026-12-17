import {
  Bar,
  BarChart,
  CartesianGrid,
  LabelList,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { useIsDark } from '../theme.js'
import { formatMetric } from '../utils/format.js'
import { formatCompactAmount } from '../utils/chartData.js'

// Chart colours, one set per theme (validated: contrast >= 3:1 on the card,
// and inside the lightness band for that theme). One series per chart, so one
// colour: the brand indigo, kept apart from the Bull blue so a chart never
// looks like it takes a side. Text uses the text greys, never the bar colour.
// Charts draw SVG, which needs real colour values, not CSS classes.
const COLORS = {
  light: { bar: '#4f46e5', grid: '#eef2f7', text: '#64748b', label: '#0b1220', cursor: '#f1f5f9' },
  dark: { bar: '#7c83f6', grid: '#1f2939', text: '#8e9bb0', label: '#f1f5f9', cursor: '#1a2232' },
}

// A column chart for ONE metric across comparable periods.
// rows: [{ period, value, metric }] from chartRows().
export default function MetricChart({ title, rows, unit, amountUnit, note }) {
  const c = COLORS[useIsDark() ? 'dark' : 'light']
  const format = (value) =>
    unit === 'lkr' ? formatCompactAmount(value, amountUnit) : formatMetric({ value, unit })
  // Axis ticks are rounder than the values: "32%", not "32.00%".
  const formatTick = (value) => {
    if (unit === 'lkr') return formatCompactAmount(value, amountUnit)
    const suffix = { percent: '%', ratio: 'x' }[unit] ?? ''
    return `${Number(value.toFixed(2))}${suffix}`
  }
  const missingPeriods = new Set(rows.filter((r) => r.value === null).map((r) => r.period))
  const hasData = rows.some((r) => r.value !== null)
  const lastWithValue = rows.findLastIndex((r) => r.value !== null)

  return (
    <figure className="rounded-xl border border-slate-200/80 bg-white p-5 shadow-[0_1px_2px_rgba(15,23,42,0.04)]">
      <figcaption>
        <h3 className="text-sm font-semibold text-ink">{title}</h3>
        {note && <p className="text-xs text-slate-500">{note}</p>}
      </figcaption>

      {hasData ? (
        <div className="mt-4 h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows} margin={{ top: 20, right: 8, bottom: 0, left: 8 }}>
              <CartesianGrid vertical={false} stroke={c.grid} />
              <XAxis dataKey="period" tickLine={false} axisLine={{ stroke: c.grid }} height={52} interval={0}
                tick={<PeriodTick missingPeriods={missingPeriods} color={c.text} />} />
              <YAxis tickFormatter={formatTick} tickLine={false} axisLine={false} width={80}
                tick={{ fill: c.text, fontSize: 12 }} />
              <ReferenceLine y={0} stroke={c.text} strokeWidth={1} />
              <Tooltip cursor={{ fill: c.cursor }}
                content={<ChartTooltip format={format} />} />
              <Bar dataKey="value" fill={c.bar} maxBarSize={24} radius={[4, 4, 0, 0]}
                isAnimationActive={false}>
                {/* Label only the latest value; the tooltip carries the rest. */}
                <LabelList dataKey="value" position="top"
                  content={(props) => (
                    props.index === lastWithValue
                      ? <BarLabel {...props} text={format(props.value)} color={c.label} />
                      : null
                  )} />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <p className="mt-4 text-sm text-slate-400">No values available for these periods.</p>
      )}
    </figure>
  )
}

function BarLabel({ x, y, width, value, text, color }) {
  // For a negative value the bar grows down, so the label goes below it.
  const below = value < 0
  return (
    <text x={x + width / 2} y={below ? y + 14 : y - 6} textAnchor="middle"
      fill={color} fontSize={12} fontWeight={600}>
      {text}
    </text>
  )
}

// The period name under each bar, plus "n/a" when that period has no value,
// so an empty slot is never mistaken for zero. The name is split over two
// lines ("9M" / "Sep 2025") so every period fits, even on a phone.
function PeriodTick({ x, y, payload, missingPeriods, color }) {
  const missing = missingPeriods.has(payload.value)
  const [length, ...rest] = String(payload.value).split(' ')
  return (
    <text x={x} y={y + 12} textAnchor="middle" fill={color} fontSize={12}>
      <tspan x={x}>{rest.length ? length : payload.value}</tspan>
      {rest.length > 0 && <tspan x={x} dy={14}>{rest.join(' ')}</tspan>}
      {missing && <tspan x={x} dy={14} fontSize={11} fontStyle="italic">n/a (missing data)</tspan>}
    </text>
  )
}

// Value first (strong), then the period and the reason or note.
function ChartTooltip({ active, payload, format }) {
  if (!active || !payload?.length) return null
  const { period, value, metric } = payload[0].payload
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm shadow-lg">
      <p className="font-semibold text-slate-900">{format(value)}</p>
      <p className="text-slate-500">{period}</p>
      {metric?.note && <p className="mt-1 max-w-56 text-xs text-slate-500">{metric.note}</p>}
    </div>
  )
}
