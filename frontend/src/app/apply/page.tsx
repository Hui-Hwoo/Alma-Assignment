'use client'

import { useState, FormEvent } from 'react'
import Link from 'next/link'
import { submitLead } from '@/lib/api'

export default function ApplyPage() {
  const [status, setStatus] = useState<'idle' | 'loading' | 'success' | 'error'>('idle')
  const [errorMsg, setErrorMsg] = useState('')

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = e.currentTarget
    const formData = new FormData(form)

    const email = formData.get('email') as string
    const file = formData.get('resume') as File

    if (!email.includes('@')) {
      setStatus('error')
      setErrorMsg('Please enter a valid email address.')
      return
    }

    if (!file || file.size === 0) {
      setStatus('error')
      setErrorMsg('Please upload a resume.')
      return
    }

    const ext = file.name.split('.').pop()?.toLowerCase()
    if (ext !== 'pdf' && ext !== 'docx') {
      setStatus('error')
      setErrorMsg('Resume must be a .pdf or .docx file.')
      return
    }

    if (file.size > 5 * 1024 * 1024) {
      setStatus('error')
      setErrorMsg('File size must be under 5MB.')
      return
    }

    setStatus('loading')
    setErrorMsg('')

    try {
      await submitLead(formData)
      setStatus('success')
      form.reset()
    } catch (err: unknown) {
      setStatus('error')
      setErrorMsg(err instanceof Error ? err.message : 'Submission failed')
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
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
          {status === 'success' ? (
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-10 text-center">
              <div className="w-16 h-16 rounded-full bg-green-50 text-green-600 flex items-center justify-center mx-auto mb-6 text-2xl">
                &#10003;
              </div>
              <h1 className="text-2xl font-bold text-gray-900 mb-3">Application Submitted</h1>
              <p className="text-gray-600 mb-2">
                Thank you for reaching out. We&apos;ve received your information and
                a confirmation email has been sent to your inbox.
              </p>
              <p className="text-sm text-gray-500 mb-8">
                One of our attorneys will review your submission and contact you within 48 hours.
              </p>
              <div className="flex gap-3 justify-center">
                <Link
                  href="/apply/update"
                  className="inline-block px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition text-sm font-medium"
                >
                  Update My Application
                </Link>
                <Link
                  href="/"
                  className="inline-block px-6 py-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition text-sm font-medium"
                >
                  Return to Home
                </Link>
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-8 sm:p-10">
              <div className="mb-8">
                <h1 className="text-2xl font-bold text-gray-900 mb-2">Submit Your Application</h1>
                <p className="text-sm text-gray-500">
                  Provide your contact details and resume below. All information is
                  kept confidential and reviewed only by our legal team.
                </p>
              </div>

              {status === 'error' && (
                <div className="mb-6 p-4 bg-red-50 border border-red-100 text-red-700 rounded-lg text-sm">
                  {errorMsg}
                </div>
              )}

              <form onSubmit={handleSubmit} className="space-y-5">
                <div className="grid sm:grid-cols-2 gap-5">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1.5">
                      First Name
                    </label>
                    <input
                      name="first_name"
                      required
                      placeholder="Jane"
                      className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent placeholder:text-gray-400"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1.5">
                      Last Name
                    </label>
                    <input
                      name="last_name"
                      required
                      placeholder="Doe"
                      className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent placeholder:text-gray-400"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1.5">
                    Email Address
                  </label>
                  <input
                    name="email"
                    type="email"
                    required
                    placeholder="jane.doe@example.com"
                    className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent placeholder:text-gray-400"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1.5">
                    Resume / CV
                  </label>
                  <input
                    name="resume"
                    type="file"
                    accept=".pdf,.docx"
                    required
                    className="w-full border border-gray-200 rounded-lg px-4 py-2.5 text-sm file:mr-4 file:py-1.5 file:px-4 file:rounded-md file:border-0 file:bg-blue-50 file:text-blue-600 file:text-sm file:font-medium file:cursor-pointer hover:file:bg-blue-100 cursor-pointer"
                  />
                  <p className="text-xs text-gray-400 mt-1.5">PDF or DOCX, up to 5 MB</p>
                </div>

                <button
                  type="submit"
                  disabled={status === 'loading'}
                  className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition font-medium text-sm disabled:opacity-50 disabled:cursor-not-allowed mt-2"
                >
                  {status === 'loading' ? 'Submitting...' : 'Submit Application'}
                </button>
              </form>

              <p className="text-xs text-gray-400 text-center mt-6">
                By submitting, you agree to our team reviewing your information for the
                purpose of an immigration consultation.
              </p>

              <p className="text-sm text-center mt-4">
                <span className="text-gray-400">Already submitted? </span>
                <Link href="/apply/update" className="text-blue-600 hover:text-blue-700 font-medium">
                  Update your application
                </Link>
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
