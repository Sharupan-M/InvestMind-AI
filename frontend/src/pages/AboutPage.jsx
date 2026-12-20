import { Card } from '../components/ui.jsx'

// A static page explaining the method. Interviewers and users both ask
// "where do the numbers come from?", so the answer is part of the app.
const STEPS = [
  {
    title: 'Data collected by hand',
    text: "Figures are copied from the companies' published financial reports. Every period records its source document and page, whether it was audited, and when it was collected. Nothing is scraped and there is no live price data.",
  },
  {
    title: 'Python calculates every ratio',
    text: 'Margins, returns, leverage and growth are calculated in Python. Growth only compares periods of the same length, such as nine months with the same nine months a year earlier. When a value cannot be calculated, the app says why instead of guessing.',
  },
  {
    title: 'AI agents research and interpret',
    text: 'The News Researcher finds recent company and market news with Google Search; Python keeps only news backed by a real source page. The Bull Analyst then builds the strongest honest case for the company and the Bear Analyst the case against it, citing figures and news.',
  },
  {
    title: 'Python checks, the Judge weighs',
    text: 'Python rejects any point that cites an unknown figure or quotes a number that does not match. The Judge then weighs only the points that passed, says which case the data supports better (or that the evidence is insufficient), and gives a Buy / Hold / Sell outlook with a disclaimer.',
  },
]

const PRINCIPLES = [
  ['Outlook, clearly labelled', 'Buy / Hold / Sell appears in one place only: the AI outlook, always with its reasoning, checks to make and a not-investment-advice disclaimer. Buy or sell language anywhere else is flagged.'],
  ['Confidence follows data quality', 'Unaudited or part-year data can never give "high" confidence, whatever the model says.'],
  ['Like with like', 'Charts and growth compare only periods of the same length. A missing value is shown as "n/a", never as zero.'],
  ['Market data from the web is labelled', 'Share prices, P/E ratios and index levels come from Google Search with a source link, never from Python, and are marked "Market data".'],
  ['News is labelled', 'News is media reporting, not audited data. Points that use it are marked "News", link to the source, and never raise the confidence.'],
  ['Nothing hidden', 'Rejected points, data notes and the source of every figure and news item are always shown.'],
]

export default function AboutPage() {
  return (
    <article className="space-y-12">
      <header className="max-w-2xl">
        <p className="text-xs font-semibold uppercase tracking-wider text-brand">How it works</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-ink">
          From published reports to evidence-checked research
        </h1>
        <p className="mt-4 text-base leading-relaxed text-slate-600">
          InvestMind AI separates what computers are good at from what language models
          are good at: Python does every calculation, the AI only interprets the results,
          and Python checks the interpretation.
        </p>
      </header>

      <ol className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {STEPS.map((step, i) => (
          <Card as="li" key={step.title} className="p-6">
            <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-ink text-sm font-semibold text-white">
              {i + 1}
            </span>
            <h2 className="mt-4 font-semibold text-ink">{step.title}</h2>
            <p className="mt-2 text-sm leading-relaxed text-slate-600">{step.text}</p>
          </Card>
        ))}
      </ol>

      <section>
        <h2 className="text-xl font-semibold tracking-tight text-ink">Principles</h2>
        <dl className="mt-4 grid gap-x-8 gap-y-6 md:grid-cols-2">
          {PRINCIPLES.map(([title, text]) => (
            <div key={title} className="border-l-2 border-brand pl-4">
              <dt className="font-semibold text-ink">{title}</dt>
              <dd className="mt-1 text-sm leading-relaxed text-slate-600">{text}</dd>
            </div>
          ))}
        </dl>
      </section>
    </article>
  )
}
