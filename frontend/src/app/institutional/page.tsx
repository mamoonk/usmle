"use client"

import { useState } from "react"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Building, Shield, BarChart3, School, Check } from "lucide-react"

export default function InstitutionalPage() {
  const [submitted, setSubmitted] = useState(false)
  const [form, setForm] = useState({ institution: "", contact: "", email: "", students: "", message: "" })

  function handleChange(e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    // In production, POST to /api/institutional/inquire
    setSubmitted(true)
  }

  const features = [
    { icon: Building, title: "Bulk Licensing", desc: "Discounted per-seat pricing for cohorts of 50+ students." },
    { icon: School, title: "Admin Dashboard", desc: "Monitor student progress, engagement, and performance metrics." },
    { icon: Shield, title: "FERPA Compliant", desc: "Full compliance under institutional data protection agreements." },
    { icon: BarChart3, title: "Outcome Tracking", desc: "Track cohort-level pass rates and score improvements over time." },
  ]

  const testimonials = [
    { quote: "Our students saw a 22% improvement in NBME practice scores after one semester.", author: "Dr. Maria Chen", role: "Associate Dean, SOM" },
    { quote: "The adaptive engine identifies weak areas faster than any other tool we've used.", author: "Prof. James Wright", role: "Director of Pre-Clinical Education" },
  ]

  return (
    <div className="min-h-screen bg-white">
      <header className="border-b border-neutral-200">
        <div className="mx-auto flex h-14 max-w-6xl items-center justify-between px-4">
          <Link href="/" className="text-lg font-bold text-blue-600">USMLE Prep</Link>
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="sm" asChild><Link href="/login">Sign In</Link></Button>
            <Button size="sm" asChild><Link href="/register">Get Started</Link></Button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-16">
        <div className="text-center">
          <h1 className="text-4xl font-bold tracking-tight">For Medical Schools & Residency Programs</h1>
          <p className="mt-4 text-lg text-neutral-500">
            Equip your students with the most adaptive USMLE preparation platform on the market.
          </p>
        </div>

        <div className="mt-16 grid gap-6 sm:grid-cols-2">
          {features.map((f) => (
            <Card key={f.title}>
              <CardHeader className="flex flex-row items-start gap-4">
                <div className="rounded-lg bg-blue-50 p-2">
                  <f.icon className="h-5 w-5 text-blue-600" />
                </div>
                <div>
                  <CardTitle className="text-base">{f.title}</CardTitle>
                  <CardDescription>{f.desc}</CardDescription>
                </div>
              </CardHeader>
            </Card>
          ))}
        </div>

        <div className="mt-16 grid gap-6 lg:grid-cols-2">
          {testimonials.map((t) => (
            <Card key={t.author}>
              <CardContent className="p-6">
                <p className="text-sm italic text-neutral-600">&ldquo;{t.quote}&rdquo;</p>
                <div className="mt-4 border-t border-neutral-100 pt-4">
                  <p className="text-sm font-medium">{t.author}</p>
                  <p className="text-xs text-neutral-400">{t.role}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        <Card className="mt-12">
          <CardHeader>
            <CardTitle>Contact Our Sales Team</CardTitle>
            <CardDescription>Fill out the form and we&apos;ll get back to you within 1&ndash;2 business days.</CardDescription>
          </CardHeader>
          <CardContent>
            {!submitted ? (
              <form onSubmit={handleSubmit} className="space-y-4">
                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Institution Name</label>
                    <Input name="institution" value={form.institution} onChange={handleChange} required placeholder="University of..." />
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Contact Name</label>
                    <Input name="contact" value={form.contact} onChange={handleChange} required placeholder="Dr. Jane Doe" />
                  </div>
                </div>
                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Email</label>
                    <Input name="email" type="email" value={form.email} onChange={handleChange} required placeholder="jane@institution.edu" />
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Approx. Student Count</label>
                    <Input name="students" type="number" value={form.students} onChange={handleChange} required placeholder="e.g. 200" />
                  </div>
                </div>
                <div className="space-y-2">
                  <label className="text-sm font-medium">Message</label>
                  <textarea
                    name="message"
                    value={form.message}
                    onChange={handleChange}
                    rows={4}
                    className="flex w-full rounded-md border border-neutral-200 bg-white px-3 py-2 text-sm ring-offset-white placeholder:text-neutral-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-neutral-900 focus-visible:ring-offset-2"
                    placeholder="Tell us about your institution's needs..."
                  />
                </div>
                <Button type="submit" size="lg" className="w-full">Send Inquiry</Button>
              </form>
            ) : (
              <div className="flex flex-col items-center py-12 text-center">
                <div className="rounded-full bg-green-100 p-3">
                  <Check className="h-6 w-6 text-green-600" />
                </div>
                <h3 className="mt-4 text-lg font-semibold">Inquiry Sent!</h3>
                <p className="mt-1 text-sm text-neutral-500">Our team will contact you shortly.</p>
              </div>
            )}
          </CardContent>
        </Card>
      </main>
    </div>
  )
}
