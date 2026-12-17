import { setTheme, useIsDark } from '../theme.js'
import { MoonIcon, SunIcon } from './icons.jsx'

// Switches between the light and dark theme; the choice is remembered.
export default function ThemeToggle() {
  const dark = useIsDark()
  const label = dark ? 'Switch to light theme' : 'Switch to dark theme'
  return (
    <button type="button" onClick={() => setTheme(dark ? 'light' : 'dark')}
      aria-label={label} title={label}
      className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-slate-200 bg-white text-slate-500 transition hover:text-ink">
      {dark ? <SunIcon className="h-4 w-4" /> : <MoonIcon className="h-4 w-4" />}
    </button>
  )
}
