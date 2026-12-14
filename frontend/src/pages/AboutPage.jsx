// A static page explaining the method. Interviewers and users both ask
// "where do the numbers come from?", so the answer is part of the app.
export default function AboutPage() {
  return (
    <article className="max-w-3xl space-y-6">
      <h1 className="text-2xl font-semibold text-slate-900">How InvestMind AI works</h1>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold">1. Data collected by hand</h2>
        <p>
          Figures are copied from the companies' published financial reports.
          Every period records its source document, whether it was audited, and
          when it was collected. Nothing is scraped and there is no live market data.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold">2. Python calculates every ratio</h2>
        <p>
          Margins, returns, leverage and growth rates are calculated in Python.
          Growth only compares periods of the same length, such as nine months
          with the same nine months a year earlier. When a value cannot be
          calculated, the app says why instead of guessing.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold">Charts compare like with like</h2>
        <p>
          Each chart shows periods of the same length only, for example three
          six-month periods. A full year next to half-years would make a
          company look as if it suddenly grew and then shrank. Periods of a
          different length stay in the tables, and a missing value is marked
          "n/a" instead of being drawn as zero.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold">3. Three AI agents interpret the numbers</h2>
        <ul className="list-disc pl-6 space-y-1">
          <li><strong>Bull Analyst</strong>: the strongest honest case for the company.</li>
          <li><strong>Bear Analyst</strong>: the strongest honest case against it.</li>
          <li>
            <strong>Judge</strong>: weighs both cases and says which one the data
            supports better, or that the evidence is insufficient, with a
            confidence level and an explanation.
          </li>
        </ul>
        <p>
          Every point must cite the calculated metrics it relies on. Python
          checks each citation and rejects points that cite unknown metrics or
          quote figures that do not match.
        </p>
      </section>

      <section className="space-y-2">
        <h2 className="text-lg font-semibold">4. No buy, sell or hold</h2>
        <p>
          The Judge never gives investment recommendations. Its confidence is
          capped by data quality: unverified, interim or unaudited data can
          never give high confidence.
        </p>
      </section>
    </article>
  )
}
