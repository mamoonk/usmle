"use client"

import { useState } from "react"
import Link from "next/link"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Check, Zap, MessageCircle, Sparkles, Users } from "lucide-react"

export default function BetaPage() {
  const [submitted, setSubmitted] = useState(false)
  const [form, setForm] = useState({
    name: "", email: "", school: "", year: "", target_exam: "", test_date: "",
  })

  function handleChange(e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    // In production: POST to /api/v1/beta/apply
    setSubmitted(true)
  }

  const benefits = [
    { icon: Zap, title: "Free Access During Beta", desc: "Full Ultimate-tier access at no cost for the entire beta period." },
    { icon: MessageCircle, title: "Direct Feedback Channel", desc: "Private Discord and weekly calls with the founding team." },
    { icon: Sparkles, title: "Exclusive Features First", desc: "Try new features weeks before general release." },
    { icon: Users, title: "Closed Cohort of 100", desc: "Join a tight-knit group of motivated peers." },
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
              <div className="inline-flex items-center gap-2 rounded-full bg-blue-50 px-4 py-1.5 text-sm font-medium text-blue-700">
                <Sparkles className="h-4 w-4" />
                Limited to 100 students
              </div>
              <h1 className="mt-4 text-4xl font-bold tracking-tight">Join the USMLE Prep Beta</h1>
              <p className="mt-4 text-lg text-neutral-500">
                Be among the first 100 students to experience the future of adaptive USMLE preparation.
              </p>
            </div>

            <div className="mt-12 grid gap-6 sm:grid-cols-2">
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
                <CardTitle>Apply for Beta Access</CardTitle>
                <CardDescription>We&apos;re selecting a diverse cohort across schools and exam stages.</CardDescription>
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
                      <Input name="year" value={form.year} onChange={handleChange} required placeholder="e.g. 2027" />
                    </div>
                  </div>
                  <div className="grid gap-4 sm:grid-cols-2">
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Target Exam</label>
                      <select
                        name="target_exam"
                        value={form.target_exam}
                        onChange={handleChange}
                        required
                        className="flex h-10 w-full rounded-md border border-neutral-200 bg-white px-3 py-2 text-sm ring-offset-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-neutral-900 focus-visible:ring-offset-2"
                      >
                        <option value="">Select exam</option>
                        <option value="step1">USMLE Step 1</option>
                        <option value="step2ck">USMLE Step 2 CK</option>
                        <option value="step3">USMLE Step 3</option>
                      </select>
                    </div>
                    <div className="space-y-2">
                      <label className="text-sm font-medium">Target Test Date</label>
                      <Input name="test_date" type="date" value={form.test_date} onChange={handleChange} required />
                    </div>
                  </div>
                  <Button type="submit" size="lg" className="w-full">Apply for Beta</Button>
                </form>
              </CardContent>
            </Card>
          </>
        ) : (
          <div className="flex flex-col items-center justify-center py-24 text-center">
            <div className="rounded-full bg-green-100 p-4">
              <Check className="h-8 w-8 text-green-600" />
            </div>
            <h2 className="mt-6 text-2xl font-bold">Application Received!</h2>
            <p className="mt-2 text-neutral-500">
              We&apos;ll review your application and notify you at <strong>{form.email}</strong> within 3&ndash;5
              business days. Due to high demand, not all applicants will be selected for the initial cohort.
            </p>
            <Button className="mt-8" asChild><Link href="/">Return Home</Link></Button>
          </div>
        )}
      </main>
    </div>
  )
}
