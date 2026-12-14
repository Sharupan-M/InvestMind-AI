import { Link, NavLink, Outlet } from 'react-router'

function navClass({ isActive }) {
  return isActive
    ? 'text-slate-900 font-medium'
    : 'text-slate-500 hover:text-slate-900'
}

// The frame around every page. <Outlet /> is where the current page appears.
export default function Layout() {
  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-800">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto max-w-6xl px-4 h-14 flex items-center justify-between">
          <Link to="/" className="text-lg font-semibold text-slate-900">
            InvestMind <span className="text-emerald-600">AI</span>
          </Link>
          <nav className="flex gap-6 text-sm">
            <NavLink to="/" end className={navClass}>Companies</NavLink>
            <NavLink to="/about" className={navClass}>How it works</NavLink>
          </nav>
        </div>
      </header>

      <main className="flex-1 mx-auto w-full max-w-6xl px-4 py-8">
        <Outlet />
      </main>

      <footer className="border-t border-slate-200 bg-white">
        <p className="mx-auto max-w-6xl px-4 py-4 text-xs text-slate-500">
          Educational research tool for Colombo Stock Exchange companies.
          Not investment advice. Figures are collected manually from company
          reports and may contain errors; always check the original source.
        </p>
      </footer>
    </div>
  )
}
