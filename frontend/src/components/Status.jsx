import { Link } from 'react-router'
import { AlertIcon, Spinner } from './icons.jsx'

// Shared loading and error states for every page.

export function Loading({ text = 'Loading…' }) {
  return (
    <div className="flex items-center gap-3 py-12 text-sm text-slate-500" role="status">
      <Spinner className="h-4 w-4 text-brand" />
      {text}
    </div>
  )
}

// "Not found" (404) is not a failure of the app - usually a mistyped
// address or an old link - so it gets a calm message and a way back.
// Other errors are shown in red; pass onRetry to offer a "Try again" button.
export function ErrorMessage({ error, onRetry }) {
  const message = error?.message ?? String(error)

  if (error?.status === 404) {
    return <NotFound message={message} />
  }

  return (
    <div className="flex gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-red-800" role="alert">
      <AlertIcon className="mt-0.5 h-4 w-4 shrink-0" />
      <div>
        <p className="text-sm font-semibold">Something went wrong</p>
        <p className="mt-1 text-sm">{message}</p>
        {onRetry && (
          <button type="button" onClick={onRetry}
            className="mt-3 rounded-md border border-red-300 bg-white px-3 py-1 text-sm font-medium hover:bg-red-100">
            Try again
          </button>
        )}
      </div>
    </div>
  )
}

export function NotFound({ title = 'Not found', message }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white px-6 py-14 text-center">
      <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">404</p>
      <h1 className="mt-2 text-xl font-semibold text-ink">{title}</h1>
      {message && <p className="mt-2 text-sm text-slate-600">{message}</p>}
      <Link to="/" className="mt-5 inline-block text-sm font-medium text-brand hover:underline">
        ← Back to all companies
      </Link>
    </div>
  )
}
