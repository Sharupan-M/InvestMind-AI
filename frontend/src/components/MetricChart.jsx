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
import { formatMetric } from '../utils/format.js'
import { formatCompactAmount } from '../utils/chartData.js'

// Chart colours (validated: contrast >= 3:1 on white). One series per chart,
// so one colour; text always uses the text greys, never the bar colour.
const BAR = '#257de0'
const GRID = '#e2e8f0'
const TEXT_SECONDARY = '#64748b'

// A column chart for ONE metric across comparable periods.
// rows: [{ period, value, metric }] from chartRows().
export default function MetricChart({ title, rows, unit, amountUnit, note }) {
  const format = (value) =>
    unit === 'lkr' ? formatCompactAmount(value, amountUnit) : formatMetric({ value, unit })
  const hasData = rows.some((r) => r.value !== null)
  const lastWithValue = rows.findLastIndex((r) => r.value !== null)

  return (
    <figure className="rounded-xl border border-slate-200 bg-white p-5">
      <figcaption>
        <h3 className="font-semibold text-slate-900">{title}</h3>
        {note && <p className="text-xs text-slate-500">{note}</p>}
      </figcaption>

      {hasData ? (
        <div className="mt-4 h-56">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={rows} margin={{ top: 20, right: 8, bottom: 0, left: 8 }}>
              <CartesianGrid vertical={false} stroke={GRID} />
              <XAxis dataKey="period" tickLine={false} axisLine={{ stroke: GRID }}
                tick={{ fill: TEXT_SECONDARY, fontSize: 12 }} />
              <YAxis tickFormatter={format} tickLine={false} axisLine={false} width={80}
                tick={{ fill: TEXT_SECONDARY, fontSize: 12 }} />
              <ReferenceLine y={0} stroke={TEXT_SECONDARY} strokeWidth={1} />
              <Tooltip cursor={{ fill: '#f1f5f9' }}
                content={<ChartTooltip format={format} />} />
              <Bar dataKey="value" fill={BAR} maxBarSize={24} radius={[4, 4, 0, 0]}
                isAnimationActive={false}>
                {/* Label only the latest value; the tooltip carries the rest. */}
                <LabelList dataKey="value" position="top"
                  content={(props) => (
                    props.index === lastWithValue
                      ? <BarLabel {...props} text={format(props.value)} />
                      : null
                  )} />
                {/* Missing values: say so at the baseline instead of a zero bar. */}
                <LabelList dataKey="value"
                  content={(props) => (
                    props.value === null ? <MissingLabel {...props} /> : null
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

function BarLabel({ x, y, width, value, text }) {
  // For a negative value the bar grows down, so the label goes below it.
  const below = value < 0
  return (
    <text x={x + width / 2} y={below ? y + 14 : y - 6} textAnchor="middle"
      fill="#0f172a" fontSize={12} fontWeight={600}>
      {text}
    </text>
  )
}

function MissingLabel({ x, y, width }) {
  return (
    <text x={x + width / 2} y={y - 6} textAnchor="middle" fill={TEXT_SECONDARY} fontSize={11}>
      n/a
    </text>
  )
}

// Value first (strong), then the period and the reason or note.
function ChartTooltip({ active, payload, format }) {
  if (!active || !payload?.length) return null
  const { period, value, metric } = payload[0].payload
  return (
    <div className="rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm shadow-md">
      <p className="font-semibold text-slate-900">{format(value)}</p>
      <p className="text-slate-500">{period}</p>
      {metric?.note && <p className="mt-1 max-w-56 text-xs text-slate-500">{metric.note}</p>}
    </div>
  )
}
