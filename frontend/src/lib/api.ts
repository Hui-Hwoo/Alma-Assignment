const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000'

export async function submitLead(formData: FormData) {
  const res = await fetch(`${API_BASE}/api/leads`, {
    method: 'POST',
    body: formData,
  })
  if (!res.ok) {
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
  return res.json()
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
