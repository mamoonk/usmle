"use client"

import { useState } from "react"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Users, Sparkles, Gift, Briefcase, Check } from "lucide-react"

export default function AmbassadorPage() {
  const [submitted, setSubmitted] = useState(false)
  const [form, setForm] = useState({ name: "", email: "", school: "", year: "", reason: "", social: "" })

  function handleChange(e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    // In production, POST to /api/ambassador/apply
    setSubmitted(true)
  }

  const benefits = [
    { icon: Sparkles, title: "Early Access", desc: "Be the first to try new features before anyone else." },
    { icon: Users, title: "Premium Features", desc: "Complimentary Ultimate tier access during your ambassadorship." },
    { icon: Gift, title: "Referral Rewards", desc: "Earn rewards for every friend who joins through your link." },
    { icon: Briefcase, title: "Resume Experience", desc: "Get a formal letter of recommendation and LinkedIn endorsement." },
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

      <main className="mx-auto max-w-4xl px-4 py-16">
        {!submitted ? (
          <>
            <div className="text-center">
              <h1 className="text-4xl font-bold tracking-tight">Join the USMLE Prep Ambassador Program</h1>
              <p className="mt-4 text-lg text-neutral-500">
                Represent your school, help fellow students succeed, and earn exclusive rewards.
              </p>
            </div>

            <div className="mt-16 grid gap-6 sm:grid-cols-2">
              {benefits.map((b) => (
                <Card key={b.title}>
                  <CardHeader className="flex flex-row items-start gap-4">
                    <div className="rounded-lg bg-blue-50 p-2">
                      <b.icon className="h-5 w-5 text-blue-600" />
                    </div>
                    <div>
                      <CardTitle className="text-base">{b.title}</CardTitle>
                      <CardDescription>{b.desc}</CardDescription>
                    </div>
                  </CardHeader>
                </Card>
              ))}
            </div>

            <Card className="mt-12">
              <CardHeader>
                <CardTitle>Apply Now</CardTitle>
                <CardDescription>We review applications on a rolling basis.</CardDescription>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-4">
                  <div className="grid gap-4 sm:grid-cols-2">
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Full Name</label>
                      <Input name="name" value={form.name} onChange={handleChange} required placeholder="John Smith" />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Email</label>
                      <Input name="email" type="email" value={form.email} onChange={handleChange} required placeholder="john@school.edu" />
                    </div>
                  </div>
                  <div className="grid gap-4 sm:grid-cols-2">
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Medical School</label>
                      <Input name="school" value={form.school} onChange={handleChange} required placeholder="University of..." />
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Graduation Year</label>
                      <Input name="year" value={form.year} onChange={handleChange} required placeholder="e.g. 2026" />
                    </div>
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Why do you want to be an ambassador?</label>
                    <textarea
                      name="reason"
                      value={form.reason}
                      onChange={handleChange}
                      required
                      rows={4}
                      className="flex w-full rounded-md border border-neutral-200 bg-white px-3 py-2 text-sm ring-offset-white placeholder:text-neutral-500 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-neutral-900 focus-visible:ring-offset-2"
                      placeholder="Tell us about yourself and why you'd be a great ambassador..."
                    />
                  </div>
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Social Media Links (optional)</label>
                    <Input name="social" value={form.social} onChange={handleChange} placeholder="Instagram, TikTok, YouTube, etc." />
                  </div>
                  <Button type="submit" size="lg" className="w-full">Submit Application</Button>
                </form>
              </CardContent>
            </Card>
          </>
        ) : (
          <div className="flex flex-col items-center justify-center py-24 text-center">
            <div className="rounded-full bg-green-100 p-4">
              <Check className="h-8 w-8 text-green-600" />
            </div>
            <h2 className="mt-6 text-2xl font-bold">Application Submitted!</h2>
            <p className="mt-2 text-neutral-500">
              Thank you for applying. We&apos;ll review your application and get back to you within 5&ndash;7 business days.
            </p>
            <Button className="mt-8" asChild><Link href="/">Return Home</Link></Button>
          </div>
        )}
      </main>
    </div>
  )
}
