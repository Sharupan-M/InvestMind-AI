// Display formatting only. Every value is calculated by the backend; these
// functions just decide how a number looks on screen.

const amount = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 })
const decimal = new Intl.NumberFormat('en-US', {
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
})

// A MetricResult's value with its unit, e.g. "31.07%", "0.50x", "LKR 3.10".
export function formatMetric(metric) {
  if (metric.value === null || metric.value === undefined) return '—'
  switch (metric.unit) {
    case 'percent':
      return `${decimal.format(metric.value)}%`
    case 'ratio':
      return `${decimal.format(metric.value)}x`
    case 'lkr_per_share':
      return `LKR ${decimal.format(metric.value)}`
    default:
      return amount.format(metric.value) // in the company's amount unit
  }
}

// "2026-09-30" -> "30 Sep 2026"
export function formatDate(isoDate) {
  if (!isoDate) return null
  const [year, month, day] = isoDate.split('-').map(Number)
  return new Date(year, month - 1, day).toLocaleDateString('en-GB', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}

const dateTime = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit',
})

// "2026-12-12T10:33:40Z" -> "12 Dec 2026, 16:03" (in the viewer's time zone)
export function formatDateTime(isoDateTime) {
  return dateTime.format(new Date(isoDateTime))
}

// A news date as reported ("2026-11-12") -> "12 Nov 2026".
export function formatNewsDate(date) {
  if (!date) return 'Date not given'
  const parsed = new Date(`${date}T00:00:00`)
  if (Number.isNaN(parsed.getTime())) return date
  return parsed.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
}
