import { CheckIcon } from './icons.jsx'

// Small labels used on several pages.

const STATUS = {
  verified: {
    text: 'Verified',
    className: 'bg-emerald-50 text-emerald-700 ring-emerald-600/20',
    title: 'Figures checked against the source reports',
    icon: true,
  },
  draft: {
    text: 'Draft · not verified',
    className: 'bg-amber-50 text-amber-800 ring-amber-600/20',
    title: 'Figures entered from the reports but not yet double-checked',
  },
  template: { text: 'No data yet', className: 'bg-slate-100 text-slate-600 ring-slate-500/20' },
}

export function Badge({ className = 'bg-slate-50 text-slate-600 ring-slate-500/20', title, children }) {
  return (
    <span title={title}
      className={`inline-flex shrink-0 items-center gap-1 whitespace-nowrap rounded-md px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${className}`}>
      {children}
    </span>
  )
}

// How far the figures can be trusted: checked against the source or not.
export function DataStatusBadge({ status }) {
  const { text, className, title, icon } = STATUS[status] ?? STATUS.template
  return (
    <Badge className={className} title={title}>
      {icon && <CheckIcon className="h-3 w-3" />}{text}
    </Badge>
  )
}

// Banks are analysed with different ratios, so this is shown clearly.
export function IndustryBadge({ type }) {
  return type === 'bank'
    ? <Badge className="bg-indigo-50 text-indigo-700 ring-indigo-600/20">Bank</Badge>
    : <Badge>Company</Badge>
}
