// Drawn illustrations (SVG), so no image files or copyrighted photos are
// needed. They are decorative only: no numbers, no real data. Colours come
// from the theme (Tailwind fill-/stroke- classes), so dark mode works.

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
