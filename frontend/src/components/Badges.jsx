// Small labels used on several pages.

const STATUS = {
  verified: { text: 'Verified', className: 'bg-emerald-50 text-emerald-700 ring-emerald-200' },
  draft: { text: 'Draft · not verified', className: 'bg-amber-50 text-amber-800 ring-amber-200' },
  template: { text: 'No data yet', className: 'bg-slate-100 text-slate-600 ring-slate-200' },
}

function Badge({ className, title, children }) {
  return (
    <span title={title}
      className={`inline-flex shrink-0 items-center whitespace-nowrap rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${className}`}>
      {children}
    </span>
  )
}

// How far the figures can be trusted: checked against the source or not.
export function DataStatusBadge({ status }) {
  const { text, className } = STATUS[status] ?? STATUS.template
  const title = status === 'draft'
    ? 'Figures were entered from the reports but not yet double-checked'
    : undefined
  return <Badge className={className} title={title}>{text}</Badge>
}

// Banks are analysed with different ratios, so this is shown clearly.
export function IndustryBadge({ type }) {
  return type === 'bank'
    ? <Badge className="bg-sky-50 text-sky-700 ring-sky-200">Bank</Badge>
    : <Badge className="bg-slate-50 text-slate-600 ring-slate-200">Company</Badge>
}
