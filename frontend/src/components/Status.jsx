import { Link } from 'react-router'

// Small shared pieces for the loading and error states of every page.

export function Loading({ text = 'Loading…' }) {
  return (
    <div className="flex items-center gap-3 py-12 text-slate-500" role="status">
      <span className="h-5 w-5 shrink-0 animate-spin rounded-full border-2 border-slate-300 border-t-emerald-600" />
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
    <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-800" role="alert">
      <p className="font-medium">Something went wrong</p>
      <p className="mt-1 text-sm">{message}</p>
      {onRetry && (
        <button type="button" onClick={onRetry}
          className="mt-3 rounded-md border border-red-300 bg-white px-3 py-1 text-sm font-medium hover:bg-red-100">
          Try again
        </button>
      )}
    </div>
  )
}

export function NotFound({ title = 'Not found', message }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white px-6 py-12 text-center">
      <h1 className="text-xl font-semibold text-slate-900">{title}</h1>
      {message && <p className="mt-2 text-slate-600">{message}</p>}
      <Link to="/" className="mt-4 inline-block font-medium text-emerald-700 hover:underline">
        ← Back to all companies
      </Link>
    </div>
  )
}
