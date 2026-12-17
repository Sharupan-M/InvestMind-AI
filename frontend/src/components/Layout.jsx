import { Link, NavLink, Outlet } from 'react-router'
import { LogoMark } from './icons.jsx'

function navClass({ isActive }) {
  return `whitespace-nowrap rounded-md px-2.5 py-1.5 text-sm transition sm:px-3 ${
    isActive ? 'bg-slate-100 font-medium text-ink' : 'text-slate-500 hover:text-ink'
  }`
}

// The frame around every page. <Outlet /> is where the current page appears.
export default function Layout() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/85 backdrop-blur">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-2 px-4 sm:px-6">
          <Link to="/" className="flex shrink-0 items-center gap-2.5">
            <LogoMark className="h-7 w-7 sm:h-8 sm:w-8" />
            <span className="whitespace-nowrap text-[17px] font-semibold tracking-tight text-ink">
              InvestMind <span className="text-brand">AI</span>
            </span>
          </Link>
          <nav className="flex items-center gap-1">
            <NavLink to="/" end className={navClass}>Companies</NavLink>
            <NavLink to="/about" className={navClass}>How it works</NavLink>
          </nav>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 sm:py-10">
        <Outlet />
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-4 py-6 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between sm:px-6">
          <div className="flex items-center gap-2">
            <LogoMark className="h-5 w-5" />
            <span className="font-medium text-slate-700">InvestMind AI</span>
            <span>· Research on Colombo Stock Exchange companies</span>
          </div>
          <p className="max-w-xl sm:text-right">
            Educational research, not investment advice. Figures are copied by hand
            from company reports; always check the original source.
          </p>
        </div>
      </footer>
    </div>
  )
}
