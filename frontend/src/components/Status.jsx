// Small shared pieces for the loading and error states of every page.

export function Loading({ text = 'Loading…' }) {
  return (
    <div className="flex items-center gap-3 py-12 text-slate-500" role="status">
      <span className="h-5 w-5 animate-spin rounded-full border-2 border-slate-300 border-t-emerald-600" />
      {text}
    </div>
  )
}

export function ErrorMessage({ error }) {
  return (
    <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-800" role="alert">
      <p className="font-medium">Something went wrong</p>
      <p className="mt-1 text-sm">{error?.message ?? String(error)}</p>
    </div>
  )
}
