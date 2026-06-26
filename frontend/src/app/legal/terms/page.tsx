import Link from "next/link"
import { Button } from "@/components/ui/button"

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex h-14 max-w-4xl items-center justify-between px-4">
          <Link href="/" className="text-lg font-bold text-blue-600">USMLE Prep</Link>
          <Button variant="ghost" size="sm" asChild><Link href="/login">Sign In</Link></Button>
        </div>
      </header>
      <main className="mx-auto max-w-3xl px-4 py-12">
        <h1 className="text-3xl font-bold">Terms of Service</h1>
        <p className="mt-2 text-sm text-neutral-400">Last updated: June 2026</p>

        <section className="mt-8 space-y-6 text-sm leading-relaxed text-neutral-700">
          <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-amber-800">
            <p className="font-medium">Non-Affiliation Disclaimer</p>
            <p className="mt-1">
              USMLE Prep is not affiliated with, endorsed by, or sponsored by the National Board of Medical Examiners (NBME),
              the Federation of State Medical Boards (FSMB), or the United States Medical Licensing Examination (USMLE)
              program. USMLE&reg; is a registered trademark of the NBME and FSMB.
            </p>
          </div>

          <h2 className="text-xl font-semibold text-neutral-900">1. Use of USMLE&reg; Marks</h2>
          <p>
            References to USMLE&reg; on this platform are made solely for nominative fair use purposes &mdash; to describe
            the intended purpose of our study aids. Our content is designed to help students prepare for the USMLE exams
            but is not created, reviewed, or approved by the NBME or FSMB.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">2. User Responsibilities</h2>
          <p>By using this platform, you agree to:</p>
          <ul className="list-disc pl-6 space-y-1">
            <li>Provide accurate registration information</li>
            <li>Maintain the confidentiality of your account credentials</li>
            <li>Use the platform solely for personal, non-commercial study purposes</li>
            <li>Comply with all applicable laws and regulations</li>
          </ul>

          <h2 className="text-xl font-semibold text-neutral-900">3. Prohibited Uses</h2>
          <p>You may not:</p>
          <ul className="list-disc pl-6 space-y-1">
            <li>Share, redistribute, or sell access to your account or content</li>
            <li>Copy, scrape, or reproduce our question bank or materials</li>
            <li>Use automated tools or bots to interact with the platform</li>
            <li>Attempt to circumvent our adaptive algorithms or security measures</li>
            <li>Impersonate another user or provide false information</li>
          </ul>

          <h2 className="text-xl font-semibold text-neutral-900">4. Account Termination</h2>
          <p>
            We reserve the right to suspend or terminate accounts that violate these terms, including but not limited to
            sharing accounts, unauthorized reproduction of content, or any activity that harms the integrity of our
            platform. No refunds will be issued for terminated accounts.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">5. Study Aid Disclaimer</h2>
          <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-amber-800">
            <p className="font-medium">Important: Not Medical Advice</p>
            <p className="mt-1">
              USMLE Prep is a study aid and test preparation tool only. It is not a substitute for medical school
              curricula, clinical training, or professional medical advice. Nothing on this platform should be
              construed as medical advice, diagnosis, or treatment recommendations.
            </p>
          </div>

          <h2 className="text-xl font-semibold text-neutral-900">6. AI-Generated Content Disclaimer</h2>
          <div className="rounded-lg border border-amber-200 bg-amber-50 p-4 text-amber-800">
            <p className="font-medium">AI Outputs Are Study Aids Only</p>
            <p className="mt-1">
              This platform uses artificial intelligence to generate explanations, summaries, and study guidance.
              These AI-generated outputs are intended solely as educational study aids and have not been individually
              reviewed by licensed physicians. While we implement quality controls and human review processes,
              AI responses may contain errors or inaccuracies. Always verify critical information with authoritative
              medical sources and your institution&apos;s curriculum. AI outputs should never be used for real patient
              care decisions.
            </p>
          </div>

          <h2 className="text-xl font-semibold text-neutral-900">7. Auto-Renewal Terms</h2>
          <p>
            Subscriptions automatically renew at the end of each billing period unless canceled at least 24 hours before
            the renewal date. You can manage or cancel your subscription from your account settings. Cancellation takes
            effect at the end of the current billing period.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">8. Refund Policy</h2>
          <p>
            We offer a 7-day money-back guarantee for new subscriptions. If you are not satisfied within the first 7
            days of your paid subscription, contact us for a full refund. After 7 days, no refunds are issued for
            partial billing periods. Annual plan refunds are prorated after the 7-day window.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">9. Governing Law</h2>
          <p>
            These terms are governed by the laws of the State of Delaware, United States. Any disputes arising from
            these terms shall be resolved in the courts of Delaware.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">10. Contact</h2>
          <p>
            For questions about these terms, contact us at <Link href="mailto:legal@usmleprep.com" className="text-blue-600 underline">legal@usmleprep.com</Link>.
          </p>
        </section>
      </main>
    </div>
  )
}
