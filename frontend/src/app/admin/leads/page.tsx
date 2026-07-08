'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { createClient } from '@/lib/supabase'
import { fetchLeads, getResumeUrl, updateLeadStatus } from '@/lib/api'

interface Lead {
  id: string
  first_name: string
  last_name: string
  email: string
  resume_original_filename?: string
  status: string
  created_at: string
}

export default function AdminLeadsPage() {
  const router = useRouter()
  const [leads, setLeads] = useState<Lead[]>([])
  const [loading, setLoading] = useState(true)
  const [token, setToken] = useState('')

  useEffect(() => {
    const supabase = createClient()

    supabase.auth.getSession().then(({ data: { session } }) => {
      if (!session) {
        router.push('/login')
        return
      }
      setToken(session.access_token)
      loadLeads(session.access_token)
    })
  }, [router])

  async function loadLeads(accessToken: string) {
    setLoading(true)
    try {
      const data = await fetchLeads(accessToken)
      setLeads(Array.isArray(data) ? data : [])
    } catch {
      // handle silently
    } finally {
      setLoading(false)
    }
  }

  async function handleViewResume(leadId: string) {
    try {
      const data = await getResumeUrl(leadId, token)
      window.open(data.url, '_blank')
    } catch {
      // handle silently
    }
  }

  async function handleMarkReachedOut(leadId: string) {
    try {
      await updateLeadStatus(leadId, 'REACHED_OUT', token)
      await loadLeads(token)
    } catch {
      // handle silently
    }
  }

  async function handleLogout() {
    const supabase = createClient()
    await supabase.auth.signOut()
    router.push('/login')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-6">
            <Link href="/" className="text-xl font-bold text-gray-900 tracking-tight">
              Alma
            </Link>
            <nav className="flex items-center gap-1 text-sm">
              <span className="px-3 py-1.5 rounded-lg bg-gray-100 text-gray-900 font-medium">Leads</span>
              <Link
                href="/admin/settings"
                className="px-3 py-1.5 rounded-lg text-gray-500 hover:text-gray-700 hover:bg-gray-50 transition"
              >
                Settings
              </Link>
            </nav>
          </div>
          <button
            onClick={handleLogout}
            className="text-sm text-gray-500 hover:text-gray-700 transition"
          >
            Sign Out
          </button>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Leads</h1>
            <p className="text-sm text-gray-500 mt-1">
              {loading ? 'Loading...' : `${leads.length} total lead${leads.length !== 1 ? 's' : ''}`}
            </p>
          </div>
        </div>

        {loading ? (
          <div className="bg-white rounded-xl border border-gray-100 p-16 text-center">
            <p className="text-gray-400">Loading leads...</p>
          </div>
        ) : leads.length === 0 ? (
          <div className="bg-white rounded-xl border border-gray-100 p-16 text-center">
            <div className="text-4xl mb-4">&#128203;</div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">No leads yet</h3>
            <p className="text-sm text-gray-500">New submissions will appear here automatically.</p>
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-100">
                  <th className="text-left px-6 py-3.5 text-xs font-semibold text-gray-500 uppercase tracking-wider">Name</th>
                  <th className="text-left px-6 py-3.5 text-xs font-semibold text-gray-500 uppercase tracking-wider">Email</th>
                  <th className="text-left px-6 py-3.5 text-xs font-semibold text-gray-500 uppercase tracking-wider">Resume</th>
                  <th className="text-left px-6 py-3.5 text-xs font-semibold text-gray-500 uppercase tracking-wider">Status</th>
                  <th className="text-left px-6 py-3.5 text-xs font-semibold text-gray-500 uppercase tracking-wider">Submitted</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {leads.map((lead) => (
                  <tr key={lead.id} className="hover:bg-gray-50/50 transition">
                    <td className="px-6 py-4">
                      <span className="text-sm font-medium text-gray-900">
                        {lead.first_name} {lead.last_name}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-600">{lead.email}</td>
                    <td className="px-6 py-4">
                      <button
                        onClick={() => handleViewResume(lead.id)}
                        className="inline-flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-700 font-medium transition"
                      >
                        <span>&#128196;</span>
                        {lead.resume_original_filename || 'View'}
                      </button>
                    </td>
                    <td className="px-6 py-4">
                      {lead.status === 'PENDING' ? (
                        <button
                          onClick={() => handleMarkReachedOut(lead.id)}
                          className="text-xs px-3 py-1.5 bg-amber-50 text-amber-700 border border-amber-200 rounded-full hover:bg-amber-100 transition font-medium"
                        >
                          Mark Reached Out
                        </button>
                      ) : (
                        <span className="text-xs px-3 py-1.5 bg-green-50 text-green-700 border border-green-200 rounded-full font-medium">
                          Reached Out
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500">
                      {new Date(lead.created_at).toLocaleDateString('en-US', {
                        month: 'short',
                        day: 'numeric',
                        year: 'numeric',
                      })}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
