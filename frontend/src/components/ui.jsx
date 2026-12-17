import { useState } from 'react'
import { Link } from 'react-router'
import { ChevronDownIcon } from './icons.jsx'

// Shared building blocks, so every page has the same look.

export function Card({ as: Tag = 'section', className = '', children, ...rest }) {
  return (
    <Tag className={`rounded-2xl border border-slate-200/80 bg-white shadow-[0_1px_2px_rgba(15,23,42,0.04)] ${className}`} {...rest}>
      {children}
    </Tag>
  )
}

// Title row inside a card, with an optional description and right-side slot.
export function CardHeader({ title, description, action, className = '' }) {
  return (
    <div className={`flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 px-6 py-4 ${className}`}>
      <div>
        <h2 className="text-[15px] font-semibold text-ink">{title}</h2>
        {description && <p className="mt-0.5 text-sm text-slate-500">{description}</p>}
      </div>
      {action}
    </div>
  )
}

// A page section heading with a small uppercase label above it.
export function SectionTitle({ eyebrow, title, description, id }) {
  return (
    <div id={id} className="scroll-mt-24">
      {eyebrow && <p className="text-xs font-semibold uppercase tracking-wider text-brand">{eyebrow}</p>}
      <h2 className="mt-1 text-xl font-semibold tracking-tight text-ink">{title}</h2>
      {description && <p className="mt-1 max-w-3xl text-sm text-slate-500">{description}</p>}
    </div>
  )
}

const BUTTON = {
  primary: 'bg-ink text-white hover:bg-slate-800 disabled:bg-slate-300',
  secondary: 'border border-slate-200 bg-white text-ink hover:bg-slate-50 disabled:text-slate-400',
}

export function Button({ variant = 'primary', className = '', children, ...rest }) {
  return (
    <button type="button"
      className={`inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium shadow-sm transition disabled:cursor-not-allowed ${BUTTON[variant]} ${className}`}
      {...rest}>
      {children}
    </button>
  )
}

export function ButtonLink({ variant = 'primary', className = '', children, ...rest }) {
  return (
    <Link className={`inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium shadow-sm transition ${BUTTON[variant]} ${className}`}
      {...rest}>
      {children}
    </Link>
  )
}

// A row that opens to show more. Used for every analysis point: the short
// headline is always visible, the detail and evidence only on click.
export function Expandable({ summary, children, defaultOpen = false, className = '' }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div className={className}>
      <button type="button" onClick={() => setOpen(!open)} aria-expanded={open}
        className="group flex w-full items-start gap-3 text-left">
        <div className="min-w-0 flex-1">{summary}</div>
        <ChevronDownIcon className={`mt-0.5 h-4 w-4 shrink-0 text-slate-400 transition group-hover:text-slate-600 ${open ? 'rotate-180' : ''}`} />
      </button>
      {open && <div className="mt-3">{children}</div>}
    </div>
  )
}

// Breadcrumb trail: [{ label, to }], the last item is the current page.
export function Breadcrumbs({ items }) {
  return (
    <nav aria-label="Breadcrumb" className="text-sm text-slate-500">
      <ol className="flex flex-wrap items-center gap-1.5">
        {items.map((item, i) => (
          <li key={item.label} className="flex items-center gap-1.5">
            {i > 0 && <span className="text-slate-300">/</span>}
            {item.to
              ? <Link to={item.to} className="hover:text-ink">{item.label}</Link>
              : <span className="font-medium text-ink" aria-current="page">{item.label}</span>}
          </li>
        ))}
      </ol>
    </nav>
  )
}
