import { useEffect, useId, useRef, useState } from 'react'
import { useNavigate } from 'react-router'
import { api } from '../api/client.js'
import { SearchIcon } from './icons.jsx'

// Header search: type a ticker or a name, pick a company, open its page.
// Press "/" or Ctrl/Cmd + K anywhere to jump here; arrow keys move, Enter opens.
export default function CompanySearch() {
  const [companies, setCompanies] = useState(null)
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(0)
  const input = useRef(null)
  const navigate = useNavigate()
  const listId = useId()

  // The list is small, so it is loaded once, the first time search is used.
  const load = () => {
    if (companies === null) api.listCompanies().then(setCompanies).catch(() => setCompanies([]))
  }

  useEffect(() => {
    const onKey = (event) => {
      const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName)
      if ((event.key === '/' && !typing) || (event.key === 'k' && (event.metaKey || event.ctrlKey))) {
        event.preventDefault()
        input.current?.focus()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const q = query.trim().toLowerCase()
  const matches = (companies ?? [])
    .filter((c) => !q || c.ticker.toLowerCase().includes(q) || c.company_name.toLowerCase().includes(q))
    .slice(0, 6)

  const go = (company) => {
    setQuery('')
    setOpen(false)
    input.current?.blur()
    navigate(`/companies/${company.ticker}`)
  }

  const onKeyDown = (event) => {
    if (event.key === 'ArrowDown') {
      event.preventDefault()
      setActive((i) => Math.min(i + 1, matches.length - 1))
    } else if (event.key === 'ArrowUp') {
      event.preventDefault()
      setActive((i) => Math.max(i - 1, 0))
    } else if (event.key === 'Enter' && matches[active]) {
      go(matches[active])
    } else if (event.key === 'Escape') {
      setOpen(false)
      input.current?.blur()
    }
  }

  return (
    <div className="relative">
      <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
      <input ref={input} type="search" value={query} placeholder="Search companies"
        role="combobox" aria-expanded={open} aria-controls={listId} aria-label="Search companies"
        aria-activedescendant={open && matches[active] ? `${listId}-${active}` : undefined}
        onFocus={() => { load(); setOpen(true) }}
        onBlur={() => setOpen(false)}
        onChange={(e) => { setQuery(e.target.value); setActive(0); setOpen(true) }}
        onKeyDown={onKeyDown}
        className="h-9 w-full rounded-lg border border-slate-200 bg-slate-50 pl-9 pr-10 text-sm text-ink placeholder:text-slate-400 focus:border-slate-300 focus:bg-white focus:outline-none lg:w-64" />
      <kbd className="pointer-events-none absolute right-2.5 top-1/2 hidden -translate-y-1/2 rounded border border-slate-200 px-1.5 text-[11px] text-slate-400 lg:block">/</kbd>

      {open && (
        <ul id={listId} role="listbox"
          className="absolute right-0 z-40 mt-2 w-72 overflow-hidden rounded-xl border border-slate-200 bg-white py-1 shadow-lg">
          {companies === null && <li className="px-3 py-2 text-sm text-slate-500">Loading…</li>}
          {companies !== null && matches.length === 0 && (
            <li className="px-3 py-2 text-sm text-slate-500">No company matches “{query}”.</li>
          )}
          {matches.map((c, i) => (
            <li key={c.ticker} id={`${listId}-${i}`} role="option" aria-selected={i === active}
              // onMouseDown, not onClick: it runs before the input loses focus.
              onMouseDown={(e) => { e.preventDefault(); go(c) }}
              onMouseEnter={() => setActive(i)}
              className={`flex cursor-pointer items-center gap-3 px-3 py-2 text-sm ${i === active ? 'bg-slate-100' : ''}`}>
              <span className="w-12 shrink-0 text-xs font-semibold text-slate-500">{c.ticker}</span>
              <span className="truncate text-ink">{c.company_name}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
