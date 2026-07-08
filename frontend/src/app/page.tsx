import Link from 'next/link'

export default function Home() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <div className="text-center space-y-8">
        <h1 className="text-4xl font-bold text-gray-900">Lead Management</h1>
        <p className="text-gray-600">Submit your application or manage leads.</p>
        <div className="flex gap-4 justify-center">
          <Link
            href="/apply"
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
          >
            Apply Now
          </Link>
          <Link
            href="/login"
            className="px-6 py-3 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300 transition"
          >
            Attorney Login
          </Link>
        </div>
      </div>
    </div>
  )
}
