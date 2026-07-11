const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'

export async function submitLead(formData: FormData) {
  const res = await fetch(`${API_BASE}/api/leads`, {
    method: 'POST',
    body: formData,
  })
  if (!res.ok) {
    if (res.status === 429) {
      throw new Error('Too many submissions. Please try again later.')
    }
    const error = await res.json().catch(() => ({ detail: 'Submission failed' }))
    throw new Error(error.detail || 'Submission failed')
  }
  return res.json()
}

export async function fetchLeads(token: string) {
  const res = await fetch(`${API_BASE}/api/leads`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Failed to fetch leads')
  const data = await res.json()
  return data.items ?? data
}

export async function getResumeUrl(leadId: string, token: string) {
  const res = await fetch(`${API_BASE}/api/leads/${leadId}/resume-url`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Failed to get resume URL')
  return res.json()
}

export async function updateLeadStatus(leadId: string, status: string, token: string) {
  const res = await fetch(`${API_BASE}/api/leads/${leadId}/status`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ status }),
  })
  if (!res.ok) throw new Error('Failed to update status')
  return res.json()
}

export async function getProfile(token: string) {
  const res = await fetch(`${API_BASE}/api/profile`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Failed to fetch profile')
  return res.json()
}

// Prospect-authenticated endpoints

export async function fetchMyLeads(token: string) {
  const res = await fetch(`${API_BASE}/api/leads/my`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Failed to fetch leads')
  const data = await res.json()
  return data.items ?? data
}

export async function getMyResumeUrl(leadId: string, token: string) {
  const res = await fetch(`${API_BASE}/api/leads/my/${leadId}/resume-url`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Failed to get resume URL')
  return res.json()
}

export async function updateLead(leadId: string, formData: FormData, token: string) {
  const res = await fetch(`${API_BASE}/api/leads/${leadId}`, {
    method: 'PUT',
    headers: { Authorization: `Bearer ${token}` },
    body: formData,
  })
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: 'Update failed' }))
    throw new Error(error.detail || 'Update failed')
  }
  return res.json()
}

// Attorney notification emails CRUD

export async function fetchNotificationEmails(token: string) {
  const res = await fetch(`${API_BASE}/api/notification-emails`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Failed to fetch notification emails')
  const data = await res.json()
  return data.items ?? data
}

export async function createNotificationEmail(name: string, email: string, token: string) {
  const res = await fetch(`${API_BASE}/api/notification-emails`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ name, email }),
  })
  if (!res.ok) throw new Error('Failed to create notification email')
  return res.json()
}

export async function updateNotificationEmail(id: string, data: { name?: string; email?: string }, token: string) {
  const res = await fetch(`${API_BASE}/api/notification-emails/${id}`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(data),
  })
  if (!res.ok) throw new Error('Failed to update notification email')
  return res.json()
}

export async function deleteNotificationEmail(id: string, token: string) {
  const res = await fetch(`${API_BASE}/api/notification-emails/${id}`, {
    method: 'DELETE',
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!res.ok) throw new Error('Failed to delete notification email')
}
