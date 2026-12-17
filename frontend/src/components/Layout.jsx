import { Link, NavLink, Outlet } from 'react-router'
import CompanySearch from './CompanySearch.jsx'
import { LogoMark } from './icons.jsx'
import ThemeToggle from './ThemeToggle.jsx'

const NAV = [
  { to: '/', label: 'Companies', end: true },
  { to: '/news', label: 'News' },
  { to: '/about', label: 'How it works' },
]

function navClass({ isActive }) {
  return `relative whitespace-nowrap px-1 py-5 text-sm transition ${
    isActive
      ? 'font-medium text-ink after:absolute after:inset-x-0 after:-bottom-px after:h-0.5 after:rounded-full after:bg-brand'
      : 'text-slate-500 hover:text-ink'
  }`
}

// The frame around every page. <Outlet /> is where the current page appears.
export default function Layout() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-x-8 gap-y-2 px-4 sm:px-6">
          <Link to="/" className="flex h-16 shrink-0 items-center gap-2.5">
            <LogoMark className="h-7 w-7 sm:h-8 sm:w-8" />
            <span className="whitespace-nowrap text-[17px] font-semibold tracking-tight text-ink">
              InvestMind <span className="text-brand">AI</span>
            </span>
            <span className="hidden rounded border border-slate-200 px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500 md:inline">
              CSE Research
            </span>
          </Link>

          <div className="ml-auto flex items-center gap-2 md:order-last">
            <div className="hidden sm:block"><CompanySearch /></div>
            <ThemeToggle />
          </div>

          {/* On phones the links wrap onto their own row under the logo. */}
          <nav aria-label="Main" className="-mt-2 flex w-full items-center gap-6 md:mt-0 md:w-auto">
            {NAV.map((item) => (
              <NavLink key={item.to} to={item.to} end={item.end} className={navClass}>{item.label}</NavLink>
            ))}
          </nav>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
        <Outlet />
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto grid max-w-7xl gap-6 px-4 py-8 text-xs text-slate-500 sm:grid-cols-[1fr_auto] sm:px-6">
          <div>
            <div className="flex items-center gap-2">
              <LogoMark className="h-5 w-5" />
              <span className="font-semibold text-slate-700">InvestMind AI</span>
              <span className="rounded border border-slate-200 px-1.5 text-[10px] font-medium">v1.1</span>
            </div>
            <p className="mt-3 max-w-xl leading-relaxed">
              Educational research on Colombo Stock Exchange companies, not investment advice.
              Figures are copied by hand from company reports; news is found by AI with Google
              Search and always linked to its source. Check the original before relying on anything.
            </p>
          </div>
          <nav aria-label="Footer" className="flex gap-6 sm:flex-col sm:gap-2 sm:text-right">
            {NAV.map((item) => (
              <Link key={item.to} to={item.to} className="hover:text-ink">{item.label}</Link>
            ))}
          </nav>
        </div>
      </footer>
    </div>
  )
}
