'use client'

import { useState, FormEvent } from 'react'
import Link from 'next/link'
import { createClient } from '@/lib/supabase'
import { fetchMyLeads, updateLead, getMyResumeUrl } from '@/lib/api'

interface LeadData {
  id: string
  first_name: string
  last_name: string
  email: string
  resume_original_filename?: string
  status: string
}

type Step = 'email' | 'otp' | 'edit' | 'success'

export default function UpdateLeadPage() {
  const [step, setStep] = useState<Step>('email')
  const [email, setEmail] = useState('')
  const [otpCode, setOtpCode] = useState('')
  const [token, setToken] = useState('')
  const [leads, setLeads] = useState<LeadData[]>([])
  const [selectedLead, setSelectedLead] = useState<LeadData | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
  const [updating, setUpdating] = useState(false)
  const [resumeLoading, setResumeLoading] = useState(false)

  async function handleSendOtp(e: FormEvent) {
    e.preventDefault()
    if (!email.includes('@')) {
      setError('Please enter a valid email address.')
      return
    }
    setLoading(true)
    setError('')
    try {
      const supabase = createClient()
      const { error: otpError } = await supabase.auth.signInWithOtp({ email })
      if (otpError) {
        setError(otpError.message)
        return
      }
      setStep('otp')
    } catch {
      setError('Failed to send verification code.')
    } finally {
      setLoading(false)
    }
  }

  async function handleVerifyOtp(e: FormEvent) {
    e.preventDefault()
    if (!otpCode.trim()) {
      setError('Please enter the verification code.')
      return
    }
    setLoading(true)
    setError('')
    try {
      const supabase = createClient()
      const { data, error: verifyError } = await supabase.auth.verifyOtp({
        email,
        token: otpCode.trim(),
        type: 'email',
      })
      if (verifyError) {
        setError(verifyError.message)
        return
      }
      const accessToken = data.session?.access_token
      if (!accessToken) {
        setError('Verification failed. Please try again.')
        return
      }
      setToken(accessToken)

      const myLeads = await fetchMyLeads(accessToken)
      if (!myLeads || myLeads.length === 0) {
        setError('No applications found for this email address.')
        return
      }
      setLeads(myLeads)
      if (myLeads.length === 1) {
        selectLead(myLeads[0])
      } else {
        setStep('edit')
      }
    } catch {
      setError('Verification failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  function selectLead(lead: LeadData) {
    setSelectedLead(lead)
    setFirstName(lead.first_name)
    setLastName(lead.last_name)
    setStep('edit')
  }

  async function handleViewResume() {
    if (!selectedLead) return
    setResumeLoading(true)
    try {
      const data = await getMyResumeUrl(selectedLead.id, token)
      window.open(data.url, '_blank')
    } catch {
      setError('Failed to load resume. Please try again.')
    } finally {
      setResumeLoading(false)
    }
  }

  async function handleUpdate(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!selectedLead) return
    if (!firstName.trim() || !lastName.trim()) {
      setError('Please fill in all required fields.')
      return
    }

    const formData = new FormData()
    formData.append('first_name', firstName.trim())
    formData.append('last_name', lastName.trim())
    formData.append('email', selectedLead.email)

    const fileInput = e.currentTarget.querySelector<HTMLInputElement>('input[name="resume"]')
    if (fileInput?.files?.[0]) {
      const file = fileInput.files[0]
      const ext = file.name.split('.').pop()?.toLowerCase()
      if (ext !== 'pdf' && ext !== 'docx') {
        setError('Resume must be a .pdf or .docx file.')
        return
      }
      if (file.size > 5 * 1024 * 1024) {
        setError('File size must be under 5MB.')
        return
      }
      formData.append('resume', file)
    }

    setUpdating(true)
    setError('')
    try {
      await updateLead(selectedLead.id, formData, token)
      setStep('success')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Update failed')
    } finally {
      setUpdating(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-100">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link href="/" className="text-xl font-bold text-gray-900 tracking-tight">
            Alma
          </Link>
          <Link href="/" className="text-sm text-gray-500 hover:text-gray-700 transition">
            &larr; Back to Home
          </Link>
        </div>
      </header>

      <div className="flex items-center justify-center px-4 py-16">
        <div className="w-full max-w-lg">
          {step === 'success' ? (
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-10 text-center">
              <div className="w-16 h-16 rounded-full bg-green-50 text-green-600 flex items-center justify-center mx-auto mb-6 text-2xl">
                &#10003;
              </div>
              <h1 className="text-2xl font-bold text-gray-900 mb-3">Application Updated</h1>
              <p className="text-gray-600 mb-8">
                Your information has been updated successfully. Our team will review the changes.
              </p>
              <Link
                href="/"
                className="inline-block px-6 py-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition text-sm font-medium"
              >
                Return to Home
              </Link>
            </div>
          ) : step === 'email' ? (
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-8 sm:p-10">
              <div className="mb-8">
                <h1 className="text-2xl font-bold text-gray-900 mb-2">Update Your Application</h1>
                <p className="text-sm text-gray-500">
                  Enter the email address you used when submitting your application.
                  We&apos;ll send you a verification code.
                </p>
              </div>

              {error && (
                <div className="mb-6 p-4 bg-red-50 border border-red-100 text-red-700 rounded-lg text-sm">
                  {error}
                </div>
              )}

              <form onSubmit={handleSendOtp} className="space-y-5">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1.5">
                    Email Address
                  </label>
                  <input
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                    placeholder="jane.doe@example.com"
                    className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent placeholder:text-gray-400"
                  />
                </div>
                <button
                  type="submit"
                  disabled={loading}
                  className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition font-medium text-sm disabled:opacity-50"
                >
                  {loading ? 'Sending...' : 'Send Verification Code'}
                </button>
              </form>
            </div>
          ) : step === 'otp' ? (
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-8 sm:p-10">
              <div className="mb-8">
                <h1 className="text-2xl font-bold text-gray-900 mb-2">Enter Verification Code</h1>
                <p className="text-sm text-gray-500">
                  We sent a verification code to <span className="font-medium text-gray-700">{email}</span>.
                  Check your inbox and enter the code below.
                </p>
              </div>

              {error && (
                <div className="mb-6 p-4 bg-red-50 border border-red-100 text-red-700 rounded-lg text-sm">
                  {error}
                </div>
              )}

              <form onSubmit={handleVerifyOtp} className="space-y-5">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1.5">
                    Verification Code
                  </label>
                  <input
                    type="text"
                    value={otpCode}
                    onChange={(e) => setOtpCode(e.target.value)}
                    required
                    placeholder="123456"
                    maxLength={8}
                    className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm text-center tracking-widest text-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
                <button
                  type="submit"
                  disabled={loading}
                  className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition font-medium text-sm disabled:opacity-50"
                >
                  {loading ? 'Verifying...' : 'Verify & Continue'}
                </button>
                <button
                  type="button"
                  onClick={() => { setStep('email'); setError(''); setOtpCode('') }}
                  className="w-full text-sm text-gray-500 hover:text-gray-700 transition"
                >
                  Use a different email
                </button>
              </form>
            </div>
          ) : (
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-8 sm:p-10">
              <div className="mb-8">
                <h1 className="text-2xl font-bold text-gray-900 mb-2">Update Your Application</h1>
                <p className="text-sm text-gray-500">
                  Update your contact details or upload a new resume below.
                </p>
              </div>

              {/* If multiple leads, show a selector */}
              {leads.length > 1 && (
                <div className="mb-6">
                  <label className="block text-xs font-medium text-gray-500 mb-2">Select Application</label>
                  <div className="space-y-2">
                    {leads.map((lead) => (
                      <button
                        key={lead.id}
                        type="button"
                        onClick={() => selectLead(lead)}
                        className={`w-full text-left p-3 rounded-lg border text-sm transition ${
                          selectedLead?.id === lead.id
                            ? 'border-blue-500 bg-blue-50'
                            : 'border-gray-200 hover:bg-gray-50'
                        }`}
                      >
                        <span className="font-medium">{lead.first_name} {lead.last_name}</span>
                        <span className="text-gray-400 ml-2">
                          {lead.status === 'REACHED_OUT' ? '(Reviewed)' : '(Pending)'}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {selectedLead && (
                <>
                  {error && (
                    <div className="mb-6 p-4 bg-red-50 border border-red-100 text-red-700 rounded-lg text-sm">
                      {error}
                    </div>
                  )}

                  <form onSubmit={handleUpdate} className="space-y-5">
                    <div className="grid sm:grid-cols-2 gap-5">
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1.5">First Name</label>
                        <input
                          value={firstName}
                          onChange={(e) => setFirstName(e.target.value)}
                          required
                          className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        />
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-gray-700 mb-1.5">Last Name</label>
                        <input
                          value={lastName}
                          onChange={(e) => setLastName(e.target.value)}
                          required
                          className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1.5">Email Address</label>
                      <input
                        type="email"
                        value={selectedLead.email}
                        readOnly
                        className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm bg-gray-50 text-gray-500 cursor-not-allowed"
                      />
                      <p className="text-xs text-gray-400 mt-1">Email cannot be changed.</p>
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1.5">Resume / CV</label>
                      {selectedLead.resume_original_filename && (
                        <div className="flex items-center gap-3 mb-2 p-3 bg-gray-50 border border-gray-200 rounded-lg">
                          <svg className="w-5 h-5 text-gray-400 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                          </svg>
                          <span className="text-sm text-gray-700 font-medium truncate">{selectedLead.resume_original_filename}</span>
                          <button
                            type="button"
                            onClick={handleViewResume}
                            disabled={resumeLoading}
                            className="ml-auto text-sm text-blue-600 hover:text-blue-800 font-medium whitespace-nowrap disabled:opacity-50"
                          >
                            {resumeLoading ? 'Loading...' : 'View Resume'}
                          </button>
                        </div>
                      )}
                      <input
                        name="resume"
                        type="file"
                        accept=".pdf,.docx"
                        className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm file:mr-4 file:py-1.5 file:px-4 file:rounded-md file:border-0 file:bg-blue-50 file:text-blue-600 file:text-sm file:font-medium file:cursor-pointer hover:file:bg-blue-100 cursor-pointer"
                      />
                      <p className="text-xs text-gray-400 mt-1.5">
                        Leave empty to keep current resume. PDF or DOCX, up to 5 MB.
                      </p>
                    </div>

                    <button
                      type="submit"
                      disabled={updating}
                      className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition font-medium text-sm disabled:opacity-50"
                    >
                      {updating ? 'Updating...' : 'Update Application'}
                    </button>
                  </form>
                </>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
