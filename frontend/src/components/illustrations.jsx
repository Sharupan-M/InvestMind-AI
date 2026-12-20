// Drawn illustrations (SVG), so no image files or copyrighted photos are
// needed. They are decorative only: no numbers, no real data. Colours come
// from the theme (Tailwind fill-/stroke- classes), so dark mode works.

// Home page: a stylised trading screen with candlesticks and a trend line.
const CANDLES = [
  [40, 150, 120, 165, 105], [70, 125, 140, 150, 112], [100, 138, 110, 146, 100],
  [130, 112, 95, 120, 86], [160, 98, 112, 124, 90], [190, 110, 84, 116, 76],
  [220, 86, 70, 96, 60], [250, 72, 88, 98, 64], [280, 86, 62, 92, 54], [310, 64, 48, 70, 40],
] // [x, open, close, low, high] in drawing units (smaller y = higher)

export function MarketIllustration({ className = '' }) {
  return (
    <svg viewBox="0 0 360 230" className={className} aria-hidden="true">
      <rect x="0.5" y="0.5" width="359" height="229" rx="14" className="fill-white stroke-slate-200" />
      <rect x="16" y="16" width="64" height="8" rx="4" className="fill-slate-200" />
      <rect x="16" y="30" width="38" height="6" rx="3" className="fill-slate-100" />
      <rect x="282" y="16" width="62" height="18" rx="9" className="fill-brand/10" />
      <circle cx="294" cy="25" r="3.5" className="fill-brand" />
      <rect x="302" y="22" width="34" height="6" rx="3" className="fill-brand/40" />
      {[60, 100, 140, 180].map((y) => (
        <line key={y} x1="16" x2="344" y1={y} y2={y} className="stroke-slate-100" strokeWidth="1" />
      ))}
      <path d="M40 140 C 90 128, 110 112, 150 104 S 230 76, 260 72 S 310 52, 330 44 L 330 200 L 40 200 Z"
        className="fill-brand/10" />
      {CANDLES.map(([x, open, close, low, high]) => {
        const up = close < open
        return (
          <g key={x} className={up ? 'fill-brand stroke-brand' : 'fill-slate-300 stroke-slate-300'}>
            <line x1={x} x2={x} y1={high} y2={low} strokeWidth="1.5" />
            <rect x={x - 6} y={Math.min(open, close)} width="12" height={Math.max(Math.abs(open - close), 3)} rx="2" />
          </g>
        )
      })}
      <path d="M40 140 C 90 128, 110 112, 150 104 S 230 76, 260 72 S 310 52, 330 44"
        fill="none" className="stroke-ink" strokeWidth="2" strokeLinecap="round" />
      <circle cx="330" cy="44" r="4.5" className="fill-white stroke-ink" strokeWidth="2" />
      {[0, 1, 2, 3, 4].map((i) => (
        <rect key={i} x={16 + i * 68} y="210" width="40" height="5" rx="2.5" className="fill-slate-100" />
      ))}
    </svg>
  )
}

// One small picture per news topic: a soft panel with a simple symbol.
const TOPIC_SHAPES = {
  market: <path d="M14 46 L30 34 L40 40 L58 22 M50 22 H58 V30" />,
  banking: <><path d="M16 28 L36 18 L56 28 Z" /><path d="M20 30 V44 M30 30 V44 M42 30 V44 M52 30 V44 M14 48 H58" /></>,
  telecom: <><path d="M36 48 V24" /><path d="M28 20 a11 11 0 0 1 16 0 M22 14 a19 19 0 0 1 28 0" /><circle cx="36" cy="24" r="2.5" /></>,
  earnings: <><rect x="18" y="32" width="8" height="14" rx="1.5" /><rect x="32" y="24" width="8" height="22" rx="1.5" /><rect x="46" y="16" width="8" height="30" rx="1.5" /></>,
  economy: <><circle cx="36" cy="32" r="16" /><path d="M20 32 H52 M36 16 C28 24 28 40 36 48 C44 40 44 24 36 16" /></>,
  policy: <><path d="M36 14 V48 M24 48 H48 M20 22 H52" /><path d="M20 22 L14 34 a6 6 0 0 0 12 0 Z M52 22 L46 34 a6 6 0 0 0 12 0 Z" /></>,
  company: <><rect x="20" y="18" width="32" height="30" rx="2" /><path d="M27 26 H31 M41 26 H45 M27 34 H31 M41 34 H45 M33 48 V41 H39 V48" /></>,
  other: <><rect x="18" y="16" width="36" height="32" rx="3" /><path d="M24 26 H48 M24 33 H48 M24 40 H40" /></>,
}

export function TopicArt({ topic = 'other', className = '' }) {
  return (
    <svg viewBox="0 0 72 64" className={className} aria-hidden="true">
      <rect width="72" height="64" rx="10" className="fill-brand/10" />
      <g fill="none" className="stroke-brand" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
        {TOPIC_SHAPES[topic] ?? TOPIC_SHAPES.other}
      </g>
    </svg>
  )
}
