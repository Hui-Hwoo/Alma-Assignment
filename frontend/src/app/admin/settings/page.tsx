'use client'

import { useEffect, useState, FormEvent } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'
import { createClient } from '@/lib/supabase'
import {
  fetchNotificationEmails,
  createNotificationEmail,
  updateNotificationEmail,
  deleteNotificationEmail,
} from '@/lib/api'

interface NotificationEmail {
  id: string
  name: string
  email: string
  created_at: string
}

export default function AdminSettingsPage() {
  const router = useRouter()
  const [token, setToken] = useState('')
  const [emails, setEmails] = useState<NotificationEmail[]>([])
  const [loading, setLoading] = useState(true)

  const [newName, setNewName] = useState('')
  const [newEmail, setNewEmail] = useState('')
  const [adding, setAdding] = useState(false)
  const [msg, setMsg] = useState<{ type: 'success' | 'error'; text: string } | null>(null)

  const [editingId, setEditingId] = useState<string | null>(null)
  const [editName, setEditName] = useState('')
  const [editEmail, setEditEmail] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    const supabase = createClient()
    supabase.auth.getSession().then(({ data: { session } }) => {
      if (!session) {
        router.push('/login')
        return
      }
      setToken(session.access_token)
      loadEmails(session.access_token)
    })
  }, [router])

  async function loadEmails(accessToken: string) {
    setLoading(true)
    try {
      const data = await fetchNotificationEmails(accessToken)
      setEmails(Array.isArray(data) ? data : [])
    } catch {
      // handle silently
    } finally {
      setLoading(false)
    }
  }

  async function handleAdd(e: FormEvent) {
    e.preventDefault()
    if (!newName.trim() || !newEmail.includes('@')) {
      setMsg({ type: 'error', text: 'Please enter a valid name and email address.' })
      return
    }
    setAdding(true)
    setMsg(null)
    try {
      await createNotificationEmail(newName.trim(), newEmail.trim(), token)
      setNewName('')
      setNewEmail('')
      setMsg({ type: 'success', text: 'Notification email added.' })
      await loadEmails(token)
    } catch {
      setMsg({ type: 'error', text: 'Failed to add email.' })
    } finally {
      setAdding(false)
    }
  }

  function startEditing(entry: NotificationEmail) {
    setEditingId(entry.id)
    setEditName(entry.name)
    setEditEmail(entry.email)
  }

  function cancelEditing() {
    setEditingId(null)
    setEditName('')
    setEditEmail('')
  }

  async function handleSaveEdit(id: string) {
    if (!editName.trim() || !editEmail.includes('@')) return
    setSaving(true)
    try {
      await updateNotificationEmail(id, { name: editName.trim(), email: editEmail.trim() }, token)
      setEditingId(null)
      await loadEmails(token)
    } catch {
      // handle silently
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(id: string) {
    try {
      await deleteNotificationEmail(id, token)
      await loadEmails(token)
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
              <Link
                href="/admin/leads"
                className="px-3 py-1.5 rounded-lg text-gray-500 hover:text-gray-700 hover:bg-gray-50 transition"
              >
                Leads
              </Link>
              <span className="px-3 py-1.5 rounded-lg bg-gray-100 text-gray-900 font-medium">Settings</span>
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

      <div className="max-w-3xl mx-auto px-6 py-8">
        <div className="mb-8">
          <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
          <p className="text-sm text-gray-500 mt-1">Manage notification recipients and preferences.</p>
        </div>

        {/* Notification Emails Section */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm">
          <div className="px-6 py-5 border-b border-gray-100">
            <h2 className="text-lg font-semibold text-gray-900">Notification Emails</h2>
            <p className="text-sm text-gray-500 mt-1">
              When a new lead is submitted, notification emails will be sent to all addresses listed below.
            </p>
          </div>

          {/* Add new email form */}
          <div className="px-6 py-4 border-b border-gray-100 bg-gray-50/50">
            <form onSubmit={handleAdd} className="flex gap-3 items-end">
              <div className="flex-1">
                <label className="block text-xs font-medium text-gray-500 mb-1">Name</label>
                <input
                  type="text"
                  value={newName}
                  onChange={(e) => setNewName(e.target.value)}
                  placeholder="e.g. Joe Chance"
                  className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              <div className="flex-1">
                <label className="block text-xs font-medium text-gray-500 mb-1">Email</label>
                <input
                  type="email"
                  value={newEmail}
                  onChange={(e) => setNewEmail(e.target.value)}
                  placeholder="e.g. joe@example.com"
                  className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
              <button
                type="submit"
                disabled={adding}
                className="px-4 py-2 bg-gray-900 text-white rounded-lg text-sm font-medium hover:bg-gray-800 transition disabled:opacity-50 whitespace-nowrap"
              >
                {adding ? 'Adding...' : 'Add'}
              </button>
            </form>
            {msg && (
              <p className={`text-sm mt-2 ${msg.type === 'success' ? 'text-green-600' : 'text-red-600'}`}>
                {msg.text}
              </p>
            )}
          </div>

          {/* Email list */}
          <div>
            {loading ? (
              <div className="px-6 py-8 text-center text-sm text-gray-400">Loading...</div>
            ) : emails.length === 0 ? (
              <div className="px-6 py-8 text-center">
                <p className="text-sm text-gray-500">No notification emails configured yet.</p>
                <p className="text-xs text-gray-400 mt-1">Add an email above to start receiving lead notifications.</p>
              </div>
            ) : (
              <ul className="divide-y divide-gray-100">
                {emails.map((entry) => (
                  <li key={entry.id} className="px-6 py-3.5 flex items-center gap-4">
                    {editingId === entry.id ? (
                      <>
                        <input
                          type="text"
                          value={editName}
                          onChange={(e) => setEditName(e.target.value)}
                          className="flex-1 border border-gray-200 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        />
                        <input
                          type="email"
                          value={editEmail}
                          onChange={(e) => setEditEmail(e.target.value)}
                          className="flex-1 border border-gray-200 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        />
                        <button
                          onClick={() => handleSaveEdit(entry.id)}
                          disabled={saving}
                          className="text-sm text-blue-600 hover:text-blue-700 font-medium disabled:opacity-50"
                        >
                          Save
                        </button>
                        <button
                          onClick={cancelEditing}
                          className="text-sm text-gray-400 hover:text-gray-600"
                        >
                          Cancel
                        </button>
                      </>
                    ) : (
                      <>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-gray-900">{entry.name}</p>
                          <p className="text-sm text-gray-500 truncate">{entry.email}</p>
                        </div>
                        <button
                          onClick={() => startEditing(entry)}
                          className="text-sm text-gray-400 hover:text-gray-600 transition"
                        >
                          Edit
                        </button>
                        <button
                          onClick={() => handleDelete(entry.id)}
                          className="text-sm text-red-400 hover:text-red-600 transition"
                        >
                          Remove
                        </button>
                      </>
                    )}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
