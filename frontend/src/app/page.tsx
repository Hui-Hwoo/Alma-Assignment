import Link from 'next/link'

const practiceAreas = [
  {
    title: 'Family-Based Immigration',
    description: 'Reunite with your loved ones through spousal visas, parent petitions, and family preference categories.',
    icon: '👨‍👩‍👧‍👦',
  },
  {
    title: 'Employment Visas',
    description: 'Navigate H-1B, L-1, O-1, and other work visa categories with strategic guidance from our team.',
    icon: '💼',
  },
  {
    title: 'Green Card Applications',
    description: 'Pursue permanent residency through employment, family sponsorship, or special immigrant categories.',
    icon: '🏡',
  },
  {
    title: 'Asylum & Refugee Status',
    description: 'Compassionate representation for those seeking protection and safety in the United States.',
    icon: '🛡️',
  },
  {
    title: 'Naturalization',
    description: 'Complete your journey to U.S. citizenship with thorough preparation and application support.',
    icon: '🇺🇸',
  },
  {
    title: 'Business Immigration',
    description: 'Investor visas, treaty trader status, and corporate immigration solutions for growing enterprises.',
    icon: '📈',
  },
]

const steps = [
  {
    number: '01',
    title: 'Submit Your Information',
    description: 'Fill out a short form with your name, email, and upload your resume or CV so we can understand your background.',
  },
  {
    number: '02',
    title: 'Receive Confirmation',
    description: 'You\'ll get an email confirmation that we received your submission. Our team is notified immediately.',
  },
  {
    number: '03',
    title: 'Attorney Review',
    description: 'One of our experienced immigration attorneys will review your information and assess your case.',
  },
  {
    number: '04',
    title: 'Personal Consultation',
    description: 'We\'ll reach out to schedule a consultation to discuss your options and develop a strategy tailored to you.',
  },
]

export default function Home() {
  return (
    <div className="min-h-screen bg-white">
      {/* Header */}
      <header className="fixed top-0 w-full bg-white/90 backdrop-blur-sm border-b border-gray-100 z-50">
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <Link href="/" className="text-xl font-bold text-gray-900 tracking-tight">
            Alma
          </Link>
          <nav className="flex items-center gap-8">
            <a href="#services" className="hidden sm:block text-sm text-gray-600 hover:text-gray-900 transition">
              Services
            </a>
            <a href="#how-it-works" className="hidden sm:block text-sm text-gray-600 hover:text-gray-900 transition">
              How It Works
            </a>
            <Link href="/apply" className="hidden sm:block text-sm text-gray-600 hover:text-gray-900 transition">
              Get Started
            </Link>
            <Link
              href="/login"
              className="text-sm text-gray-500 hover:text-gray-700 transition"
            >
              Staff Login
            </Link>
          </nav>
        </div>
      </header>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-6">
        <div className="max-w-4xl mx-auto text-center">
          <p className="text-sm font-semibold text-blue-600 tracking-widest uppercase mb-4">
            Immigration Law Services
          </p>
          <h1 className="text-5xl sm:text-6xl font-bold text-gray-900 leading-tight mb-6">
            Your Path to a<br />New Beginning
          </h1>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto mb-10 leading-relaxed">
            Navigating immigration law can be overwhelming. Our experienced attorneys
            provide personalized guidance at every step, from visa applications to
            citizenship — so you can focus on building your future.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link
              href="/apply"
              className="px-8 py-4 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition font-medium text-base shadow-sm"
            >
              Start Your Assessment
            </Link>
            <a
              href="#how-it-works"
              className="px-8 py-4 bg-white text-gray-700 rounded-lg hover:bg-gray-50 transition font-medium text-base border border-gray-200"
            >
              Learn How It Works
            </a>
          </div>
          <p className="text-sm text-gray-400 mt-4">
            Already submitted?{' '}
            <Link href="/apply/update" className="text-blue-600 hover:text-blue-700 font-medium">
              Update your application
            </Link>
          </p>
        </div>
      </section>

      {/* Trust Bar */}
      <section className="py-8 bg-gray-50 border-y border-gray-100">
        <div className="max-w-5xl mx-auto px-6 flex flex-wrap justify-center gap-x-12 gap-y-4 text-sm text-gray-500">
          <div className="flex items-center gap-2">
            <span className="text-green-500 text-base">&#10003;</span>
            Free initial assessment
          </div>
          <div className="flex items-center gap-2">
            <span className="text-green-500 text-base">&#10003;</span>
            Confidential and secure
          </div>
          <div className="flex items-center gap-2">
            <span className="text-green-500 text-base">&#10003;</span>
            Response within 48 hours
          </div>
          <div className="flex items-center gap-2">
            <span className="text-green-500 text-base">&#10003;</span>
            Licensed attorneys
          </div>
        </div>
      </section>

      {/* Practice Areas */}
      <section id="services" className="py-20 px-6">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-14">
            <p className="text-sm font-semibold text-blue-600 tracking-widest uppercase mb-3">
              What We Do
            </p>
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Comprehensive Immigration Services
            </h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              Whether you&apos;re seeking a work visa, reuniting with family, or pursuing
              citizenship, our team has the expertise to guide you.
            </p>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {practiceAreas.map((area) => (
              <div
                key={area.title}
                className="p-6 rounded-xl border border-gray-100 hover:border-blue-100 hover:shadow-md transition bg-white"
              >
                <div className="text-3xl mb-4">{area.icon}</div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">{area.title}</h3>
                <p className="text-sm text-gray-600 leading-relaxed">{area.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-20 px-6 bg-gray-50">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-14">
            <p className="text-sm font-semibold text-blue-600 tracking-widest uppercase mb-3">
              How It Works
            </p>
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Getting Started Is Simple
            </h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              We&apos;ve streamlined the process so you can connect with an attorney quickly
              and without hassle.
            </p>
          </div>

          <div className="space-y-8">
            {steps.map((step) => (
              <div
                key={step.number}
                className="flex gap-6 items-start bg-white rounded-xl p-6 border border-gray-100"
              >
                <div className="flex-shrink-0 w-12 h-12 rounded-full bg-blue-50 text-blue-600 font-bold flex items-center justify-center text-sm">
                  {step.number}
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-1">{step.title}</h3>
                  <p className="text-sm text-gray-600 leading-relaxed">{step.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* What We Need From You */}
      <section className="py-20 px-6">
        <div className="max-w-4xl mx-auto">
          <div className="text-center mb-14">
            <p className="text-sm font-semibold text-blue-600 tracking-widest uppercase mb-3">
              What to Prepare
            </p>
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Information We&apos;ll Need
            </h2>
            <p className="text-gray-600 max-w-2xl mx-auto">
              To get started, we just need a few basic details. The initial submission
              takes less than two minutes.
            </p>
          </div>

          <div className="grid sm:grid-cols-2 gap-6 max-w-2xl mx-auto">
            <div className="flex items-start gap-4 p-5 rounded-xl bg-gray-50 border border-gray-100">
              <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center flex-shrink-0 text-lg">
                &#9993;
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-1">Contact Details</h4>
                <p className="text-sm text-gray-600">Your full name and email address so we can reach you.</p>
              </div>
            </div>
            <div className="flex items-start gap-4 p-5 rounded-xl bg-gray-50 border border-gray-100">
              <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center flex-shrink-0 text-lg">
                &#128196;
              </div>
              <div>
                <h4 className="font-semibold text-gray-900 mb-1">Resume or CV</h4>
                <p className="text-sm text-gray-600">Upload a PDF or DOCX (up to 5 MB) so we can review your background.</p>
              </div>
            </div>
          </div>

          <p className="text-center text-sm text-gray-500 mt-8">
            Your information is kept strictly confidential and is only reviewed by our legal team.
          </p>
        </div>
      </section>

      {/* CTA / Get Started */}
      <section id="get-started" className="py-20 px-6 bg-gray-900">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-4">
            Ready to Take the Next Step?
          </h2>
          <p className="text-gray-400 mb-8 max-w-xl mx-auto leading-relaxed">
            Submit your information and one of our immigration attorneys will review your
            case and reach out to you personally.
          </p>
          <Link
            href="/apply"
            className="inline-block px-10 py-4 bg-blue-600 text-white rounded-lg hover:bg-blue-500 transition font-medium text-base shadow-lg"
          >
            Submit Your Application
          </Link>
          <p className="text-gray-500 text-xs mt-4">
            No fees. No obligation. Just a conversation about your options.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-6 bg-gray-950 border-t border-gray-800">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="text-sm text-gray-500">
            &copy; {new Date().getFullYear()} Alma Immigration Law. All rights reserved.
          </div>
          <div className="flex items-center gap-6 text-sm text-gray-500">
            <a href="#services" className="hover:text-gray-300 transition">Services</a>
            <a href="#how-it-works" className="hover:text-gray-300 transition">Process</a>
            <Link href="/apply" className="hover:text-gray-300 transition">Apply</Link>
          </div>
        </div>
      </footer>
    </div>
  )
}
