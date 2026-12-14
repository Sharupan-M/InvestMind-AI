// Prepare metrics for charts. No calculation happens here: values come
// from the backend; this only chooses WHICH periods may share a chart.

// Bars side by side invite comparison, so a chart only shows periods of the
// same length (e.g. three 6-month periods). Mixing a 12-month year with
// 6-month periods would make figures look as if they jumped and crashed.
//
// Picks the period length with the most periods (ties: the most recent).
export function comparablePeriods(periods) {
  const groups = new Map()
  for (const p of periods) {
    const key = `${p.period_type}-${p.months}`
    if (!groups.has(key)) groups.set(key, [])
    groups.get(key).push(p)
  }
  let best = []
  for (const group of groups.values()) {
    const newer = group.at(-1)?.period_end > best.at(-1)?.period_end
    if (group.length > best.length || (group.length === best.length && newer)) best = group
  }
  const excluded = periods.filter((p) => !best.includes(p))
  return { periods: best, excluded }
}

// One row per period for one metric key, e.g. "revenue".
export function chartRows(analysis, key, periods) {
  return periods.map((p) => {
    const metric = analysis.metrics.find((m) => m.key === key && m.period === p.label)
    return { period: p.label, value: metric?.value ?? null, metric }
  })
}

const UNIT_SIZE = { LKR: 1, 'LKR thousands': 1e3, 'LKR millions': 1e6 }
const compact = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 1 })

// Amounts are stored in the report's unit (often LKR thousands); on a chart
// they read better as whole rupees in short form: 144,051,762 thousands
// -> "LKR 144.1B".
export function formatCompactAmount(value, amountUnit) {
  if (value === null || value === undefined) return 'n/a'
  return `LKR ${compact.format(value * (UNIT_SIZE[amountUnit] ?? 1))}`
}
