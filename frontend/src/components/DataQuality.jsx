import { InfoIcon } from './icons.jsx'
import { Card } from './ui.jsx'

// Everything the backend reported as missing or limited, so the reader
// knows how far to trust the figures before reading them.
export default function DataQuality({ items }) {
  if (!items?.length) return null
  return (
    <Card className="border-amber-200/80 bg-amber-50/40 p-6">
      <div className="flex items-start gap-3">
        <InfoIcon className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
        <div>
          <h2 className="text-[15px] font-semibold text-ink">Data notes</h2>
          <p className="mt-0.5 text-sm text-slate-500">
            Keep these in mind when reading the figures and the AI research.
          </p>
          <ul className="mt-3 grid gap-x-8 gap-y-1.5 text-sm text-slate-700 md:grid-cols-2">
            {items.map((item) => (
              <li key={item} className="flex gap-2">
                <span className="mt-2 h-1 w-1 shrink-0 rounded-full bg-amber-500" />
                {item}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </Card>
  )
}
