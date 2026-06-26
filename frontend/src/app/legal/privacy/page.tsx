import Link from "next/link"
import { Button } from "@/components/ui/button"

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex h-14 max-w-4xl items-center justify-between px-4">
          <Link href="/" className="text-lg font-bold text-blue-600">USMLE Prep</Link>
          <Button variant="ghost" size="sm" asChild><Link href="/login">Sign In</Link></Button>
        </div>
      </header>
      <main className="mx-auto max-w-3xl px-4 py-12">
        <h1 className="text-3xl font-bold">Privacy Policy</h1>
        <p className="mt-2 text-sm text-neutral-400">Last updated: June 2026</p>

        <section className="mt-8 space-y-6 text-sm leading-relaxed text-neutral-700">
          <h2 className="text-xl font-semibold text-neutral-900">1. Data We Collect</h2>
          <p>We collect the following categories of data:</p>
          <ul className="list-disc pl-6 space-y-1">
            <li><strong>Account Data:</strong> name, email address, password (hashed), school, graduation year</li>
            <li><strong>Usage Data:</strong> question attempts, answers, time spent, performance metrics, study patterns</li>
            <li><strong>Device Data:</strong> browser type, operating system, IP address, device identifiers</li>
            <li><strong>Payment Data:</strong> processed securely through Stripe; we do not store full credit card numbers</li>
          </ul>

          <h2 className="text-xl font-semibold text-neutral-900">2. Purpose of Data Collection</h2>
          <p>We use your data to:</p>
          <ul className="list-disc pl-6 space-y-1">
            <li>Provide and personalize your study experience (adaptive algorithms, spaced repetition)</li>
            <li>Generate performance analytics and score predictions</li>
            <li>Process payments and manage subscriptions</li>
            <li>Send service-related communications</li>
            <li>Improve our platform and content</li>
          </ul>

          <h2 className="text-xl font-semibold text-neutral-900">3. Data Retention</h2>
          <p>
            We retain your account data for as long as your account is active. After account deletion, we retain
            anonymized usage data for analytics purposes. You may request deletion of your data at any time.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">4. Cookie Policy</h2>
          <p>
            We use essential cookies for authentication and session management. We also use analytics cookies to
            understand platform usage. You can control non-essential cookies through our cookie consent banner.
            We do not use third-party advertising cookies.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">5. Your Rights (CCPA & GDPR)</h2>
          <p>Depending on your jurisdiction, you have the right to:</p>
          <ul className="list-disc pl-6 space-y-1">
            <li><strong>Access:</strong> Request a copy of your personal data</li>
            <li><strong>Deletion:</strong> Request deletion of your personal data</li>
            <li><strong>Portability:</strong> Receive your data in a machine-readable format</li>
            <li><strong>Correction:</strong> Correct inaccurate data</li>
            <li><strong>Objection:</strong> Object to processing of your data</li>
            <li><strong>Non-Discrimination:</strong> Exercise your rights without fear of discrimination</li>
          </ul>
          <p>
            To exercise these rights, contact us at{" "}
            <Link href="mailto:privacy@usmleprep.com" className="text-blue-600 underline">privacy@usmleprep.com</Link>.
            We will respond within 30 days.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">6. Data Security</h2>
          <p>
            We implement industry-standard security measures including:
          </p>
          <ul className="list-disc pl-6 space-y-1">
            <li>Encryption at rest (AES-256) and in transit (TLS 1.3)</li>
            <li>Password hashing using bcrypt</li>
            <li>Regular security audits and penetration testing</li>
            <li>Access controls and least-privilege principles for staff</li>
          </ul>

          <h2 className="text-xl font-semibold text-neutral-900">7. Third-Party Processors</h2>
          <p>We use the following third-party services:</p>
          <ul className="list-disc pl-6 space-y-1">
            <li><strong>Stripe:</strong> Payment processing (see their privacy policy for details)</li>
            <li><strong>Vercel:</strong> Application hosting</li>
            <li><strong>Neon:</strong> Database hosting</li>
          </ul>

          <h2 className="text-xl font-semibold text-neutral-900">8. HIPAA Notice</h2>
          <div className="rounded-lg border border-blue-200 bg-blue-50 p-4 text-blue-800">
            <p className="font-medium">HIPAA Does Not Apply</p>
            <p className="mt-1">
              USMLE Prep is not a covered entity or business associate under HIPAA. We do not collect, store, or
              process protected health information (PHI). This platform is an educational study aid, not a healthcare
              service. Do not enter any patient health information into this platform.
            </p>
          </div>

          <h2 className="text-xl font-semibold text-neutral-900">9. FERPA Notice</h2>
          <p>
            FERPA compliance applies only when USMLE Prep is used under a direct contract with an educational
            institution. For individual users, FERPA does not apply. Institutional customers should refer to their
            Data Protection Agreement for FERPA-specific terms.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">10. Contact for Privacy Inquiries</h2>
          <p>
            Data Protection Officer:{" "}
            <Link href="mailto:dpo@usmleprep.com" className="text-blue-600 underline">dpo@usmleprep.com</Link>
            <br />
            Mailing address: 100 Innovation Drive, Suite 200, Wilmington, DE 19801
          </p>
        </section>
      </main>
    </div>
  )
}
