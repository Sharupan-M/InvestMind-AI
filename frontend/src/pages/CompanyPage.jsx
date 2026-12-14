import { Link, useParams } from 'react-router'

// Placeholder: the company page is built on Day 9.
export default function CompanyPage() {
  const { ticker } = useParams()
  return (
    <div>
      <Link to="/" className="text-sm text-emerald-700 hover:underline">← All companies</Link>
      <h1 className="mt-4 text-2xl font-semibold">{ticker}</h1>
      <p className="mt-2 text-slate-500">Company details are coming next.</p>
    </div>
  )
}
