import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Eye, Keyboard, Sun, Ear, Monitor, Check } from "lucide-react"

const commitments = [
  { icon: Eye, title: "WCAG 2.1/2.2 AA Target", desc: "We aim to meet WCAG 2.1 Level AA standards, with ongoing work toward WCAG 2.2 compliance." },
  { icon: Ear, title: "Screen Reader Support", desc: "All interactive elements are labeled with ARIA attributes and are compatible with JAWS, NVDA, and VoiceOver." },
  { icon: Sun, title: "High-Contrast Modes", desc: "Themes support high-contrast mode via system preferences and manual toggle. All text meets WCAG contrast ratios." },
  { icon: Keyboard, title: "Keyboard-Only Navigation", desc: "All functionality is accessible via keyboard. Focus indicators are visible and logical tab order is maintained." },
  { icon: Monitor, title: "Accommodation-Aware Exam Timing", desc: "Exam simulation mode supports extended time accommodations. Users can configure extra time per block." },
  { icon: Check, title: "Section 508 Compliance", desc: "For public institutions, our platform supports Section 508 requirements under institutional contracts." },
]

export default function AccessibilityPage() {
  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex h-14 max-w-4xl items-center justify-between px-4">
          <Link href="/" className="text-lg font-bold text-blue-600">USMLE Prep</Link>
          <Button variant="ghost" size="sm" asChild><Link href="/login">Sign In</Link></Button>
        </div>
      </header>
      <main className="mx-auto max-w-3xl px-4 py-12">
        <h1 className="text-3xl font-bold">Accessibility Statement</h1>
        <p className="mt-2 text-sm text-neutral-400">Last updated: June 2026</p>

        <p className="mt-6 text-sm leading-relaxed text-neutral-700">
          USMLE Prep is committed to ensuring digital accessibility for all users, including those with disabilities.
          We continuously work to improve the user experience and apply relevant accessibility standards.
        </p>

        <div className="mt-10 grid gap-6">
          {commitments.map((c) => (
            <div key={c.title} className="flex gap-4 rounded-lg border border-neutral-200 p-5">
              <div className="mt-0.5 rounded-lg bg-blue-50 p-2">
                <c.icon className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <h3 className="font-semibold text-neutral-900">{c.title}</h3>
                <p className="mt-1 text-sm text-neutral-600">{c.desc}</p>
              </div>
            </div>
          ))}
        </div>

        <section className="mt-12 space-y-4 text-sm leading-relaxed text-neutral-700">
          <h2 className="text-xl font-semibold text-neutral-900">Conformance Status</h2>
          <p>
            The Web Content Accessibility Guidelines (WCAG) define requirements for designers and developers to
            improve accessibility for people with disabilities. We target WCAG 2.1 Level AA as our baseline, with
            ongoing work toward WCAG 2.2 Level AA.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">Known Limitations</h2>
          <p>We are actively working on:</p>
          <ul className="list-disc pl-6 space-y-1">
            <li>Comprehensive keyboard navigation for the CCS simulation interface</li>
            <li>Improved ARIA labels for dynamically generated content</li>
            <li>Screen reader announcements for timer and alert components</li>
          </ul>

          <h2 className="text-xl font-semibold text-neutral-900">Feedback</h2>
          <p>
            We welcome your feedback on the accessibility of USMLE Prep. Please contact us at{" "}
            <Link href="mailto:accessibility@usmleprep.com" className="text-blue-600 underline">
              accessibility@usmleprep.com
            </Link>{" "}
            or call (555) 123-4567. We aim to respond within 3 business days.
          </p>

          <h2 className="text-xl font-semibold text-neutral-900">Accommodations</h2>
          <p>
            If you need specific accommodations not yet available in the platform, please reach out to our support
            team. We work with individual users and institutions to provide alternative access arrangements where
            possible.
          </p>
        </section>
      </main>
    </div>
  )
}
