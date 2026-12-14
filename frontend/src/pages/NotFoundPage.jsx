import { Link } from 'react-router'

export default function NotFoundPage() {
  return (
    <div className="text-center py-16">
      <h1 className="text-2xl font-semibold">Page not found</h1>
      <Link to="/" className="mt-4 inline-block text-emerald-700 hover:underline">
        Back to companies
      </Link>
    </div>
  )
}
