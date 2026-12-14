// Everything the backend reported as missing or limited, so the reader
// knows how far to trust the figures before reading them.
export default function DataQuality({ items }) {
  if (!items?.length) return null
  return (
    <section className="rounded-xl border border-amber-200 bg-amber-50 p-5">
      <h2 className="font-semibold text-amber-900">Data limitations</h2>
      <p className="mt-1 text-sm text-amber-800">
        Keep these in mind when reading the figures and the AI analysis.
      </p>
      <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-amber-900">
        {items.map((item) => <li key={item}>{item}</li>)}
      </ul>
    </section>
  )
}
