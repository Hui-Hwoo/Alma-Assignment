'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { createClient } from '@/lib/supabase'
import { fetchLeads, getResumeUrl, updateLeadStatus } from '@/lib/api'

interface Lead {
  id: string
  first_name: string
  last_name: string
  email: string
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
      setLeads(data)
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

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <p className="text-gray-500">Loading...</p>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 p-8">
      <div className="max-w-6xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <h1 className="text-2xl font-bold text-gray-900">Leads</h1>
          <button
            onClick={handleLogout}
            className="px-4 py-2 bg-gray-200 text-gray-800 rounded-lg hover:bg-gray-300 transition"
          >
            Logout
          </button>
        </div>

        <div className="bg-white rounded-xl shadow-md overflow-hidden">
          <table className="w-full">
            <thead className="bg-gray-50 border-b">
              <tr>
                <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">Name</th>
                <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">Email</th>
                <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">Resume</th>
                <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">Status</th>
                <th className="text-left px-6 py-3 text-sm font-medium text-gray-500">Submitted</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {leads.map((lead) => (
                <tr key={lead.id}>
                  <td className="px-6 py-4 text-sm text-gray-900">
                    {lead.first_name} {lead.last_name}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-600">{lead.email}</td>
                  <td className="px-6 py-4">
                    <button
                      onClick={() => handleViewResume(lead.id)}
                      className="text-sm text-blue-600 hover:underline"
                    >
                      View Resume
                    </button>
                  </td>
                  <td className="px-6 py-4">
                    {lead.status === 'PENDING' ? (
                      <button
                        onClick={() => handleMarkReachedOut(lead.id)}
                        className="text-sm px-3 py-1 bg-yellow-100 text-yellow-800 rounded-full hover:bg-yellow-200 transition"
                      >
                        Mark Reached Out
                      </button>
                    ) : (
                      <span className="text-sm px-3 py-1 bg-green-100 text-green-800 rounded-full">
                        Reached Out
                      </span>
                    )}
                  </td>
                  <td className="px-6 py-4 text-sm text-gray-600">
                    {new Date(lead.created_at).toLocaleDateString()}
                  </td>
                </tr>
              ))}
              {leads.length === 0 && (
                <tr>
                  <td colSpan={5} className="px-6 py-8 text-center text-gray-500">
                    No leads yet.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
