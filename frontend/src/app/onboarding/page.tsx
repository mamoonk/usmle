"use client"

import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import { auth, loadTokens, clearTokens } from "@/lib/api"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { ArrowRight, ArrowLeft, CheckCircle2, BookOpen, Calendar, Clock } from "lucide-react"
import { cn } from "@/lib/utils"

const EXAMS = [
  {
    id: "step_1",
    label: "USMLE Step 1",
    description: "Basic sciences — pass/fail gateway to clinical rotations",
    badge: "Pass/Fail",
    badgeColor: "bg-blue-100 text-blue-700",
  },
  {
    id: "step_2_ck",
    label: "USMLE Step 2 CK",
    description: "Clinical knowledge — the primary scored exam residency programs use",
    badge: "Scored",
    badgeColor: "bg-green-100 text-green-700",
  },
  {
    id: "step_3",
    label: "USMLE Step 3",
    description: "Independent practice — two-day exam including CCS cases",
    badge: "Scored",
    badgeColor: "bg-purple-100 text-purple-700",
  },
]

const HOUR_PRESETS = [
  { label: "Light", hours: 20, description: "~3 hr/day" },
  { label: "Moderate", hours: 35, description: "~5 hr/day" },
  { label: "Intensive", hours: 50, description: "~7 hr/day" },
  { label: "Full-time", hours: 70, description: "~10 hr/day" },
]

export default function OnboardingPage() {
  const router = useRouter()
  const [step, setStep] = useState(1)
  const [exam, setExam] = useState<string | null>(null)
  const [testDate, setTestDate] = useState("")
  const [weeklyHours, setWeeklyHours] = useState(35)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Redirect to login if not authenticated
  useEffect(() => {
    loadTokens()
    auth.me().catch(() => {
      clearTokens()
      router.push("/login")
    })
  }, [router])

  // Min test date = 2 weeks from today
  const minDate = new Date()
  minDate.setDate(minDate.getDate() + 14)
  const minDateStr = minDate.toISOString().split("T")[0]

  async function handleFinish() {
    if (!exam || saving) return
    setSaving(true)
    setError(null)
    try {
      await auth.updateProfile({
        target_exam: exam,
        test_date: testDate ? new Date(testDate).toISOString() : undefined,
        weekly_hours: weeklyHours,
      })
      router.push("/dashboard")
    } catch {
      setError("Failed to save. Please try again.")
      setSaving(false)
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-gradient-to-br from-blue-50 via-white to-neutral-50">
      {/* Logo */}
      <div className="p-6">
        <span className="text-xl font-bold text-blue-600">USMLE Prep</span>
      </div>

      <div className="flex flex-1 items-center justify-center px-4 py-12">
        <div className="w-full max-w-lg">
          {/* Progress */}
          <div className="mb-8 flex items-center gap-3">
            {[1, 2, 3].map((s) => (
              <div key={s} className="flex items-center gap-3">
                <div className={cn(
                  "flex h-8 w-8 items-center justify-center rounded-full text-sm font-semibold transition-all",
                  s < step ? "bg-blue-600 text-white" :
                  s === step ? "bg-blue-600 text-white ring-4 ring-blue-100" :
                  "bg-neutral-100 text-neutral-400"
                )}>
                  {s < step ? <CheckCircle2 className="h-4 w-4" /> : s}
                </div>
                {s < 3 && (
                  <div className={cn(
                    "h-0.5 w-16 rounded transition-all",
                    s < step ? "bg-blue-600" : "bg-neutral-200"
                  )} />
                )}
              </div>
            ))}
            <span className="ml-2 text-sm text-neutral-400">Step {step} of 3</span>
          </div>

          {/* Step 1: Exam selection */}
          {step === 1 && (
            <div className="space-y-6">
              <div>
                <h1 className="text-2xl font-bold text-neutral-900">Which exam are you preparing for?</h1>
                <p className="mt-1 text-neutral-500">
                  We'll tailor your Q-Bank, study schedule, and score predictions accordingly.
                </p>
              </div>
              <div className="space-y-3">
                {EXAMS.map((e) => (
                  <button
                    key={e.id}
                    onClick={() => setExam(e.id)}
                    className={cn(
                      "w-full rounded-xl border-2 p-4 text-left transition-all",
                      exam === e.id
                        ? "border-blue-600 bg-blue-50"
                        : "border-neutral-200 bg-white hover:border-blue-200 hover:bg-blue-50/40"
                    )}
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <div className="flex items-center gap-2">
                          <BookOpen className={cn("h-4 w-4", exam === e.id ? "text-blue-600" : "text-neutral-400")} />
                          <span className="font-semibold text-neutral-900">{e.label}</span>
                        </div>
                        <p className="mt-1 text-sm text-neutral-500">{e.description}</p>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className={cn("rounded-full px-2 py-0.5 text-xs font-medium", e.badgeColor)}>
                          {e.badge}
                        </span>
                        {exam === e.id && (
                          <CheckCircle2 className="h-5 w-5 text-blue-600" />
                        )}
                      </div>
                    </div>
                  </button>
                ))}
              </div>
              <Button
                className="w-full gap-2"
                size="lg"
                disabled={!exam}
                onClick={() => setStep(2)}
              >
                Continue
                <ArrowRight className="h-4 w-4" />
              </Button>
            </div>
          )}

          {/* Step 2: Test date */}
          {step === 2 && (
            <div className="space-y-6">
              <div>
                <h1 className="text-2xl font-bold text-neutral-900">When is your exam?</h1>
                <p className="mt-1 text-neutral-500">
                  Your study plan and readiness tracker will count down to this date.
                  You can change it later.
                </p>
              </div>
              <div className="rounded-xl border-2 border-neutral-200 bg-white p-6">
                <div className="flex items-center gap-3 text-neutral-600">
                  <Calendar className="h-5 w-5 text-blue-600" />
                  <label className="font-medium">Exam date</label>
                </div>
                <Input
                  type="date"
                  value={testDate}
                  min={minDateStr}
                  onChange={(e) => setTestDate(e.target.value)}
                  className="mt-3 text-base"
                />
                {!testDate && (
                  <p className="mt-2 text-xs text-neutral-400">
                    No date yet? You can set one later from your profile.
                  </p>
                )}
              </div>
              <div className="flex gap-3">
                <Button variant="outline" className="flex-1 gap-2" onClick={() => setStep(1)}>
                  <ArrowLeft className="h-4 w-4" />
                  Back
                </Button>
                <Button className="flex-1 gap-2" onClick={() => setStep(3)}>
                  {testDate ? "Continue" : "Skip for now"}
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </div>
            </div>
          )}

          {/* Step 3: Weekly hours */}
          {step === 3 && (
            <div className="space-y-6">
              <div>
                <h1 className="text-2xl font-bold text-neutral-900">How much time can you study each week?</h1>
                <p className="mt-1 text-neutral-500">
                  We'll build a realistic daily schedule around your availability.
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3">
                {HOUR_PRESETS.map((p) => (
                  <button
                    key={p.hours}
                    onClick={() => setWeeklyHours(p.hours)}
                    className={cn(
                      "rounded-xl border-2 p-4 text-left transition-all",
                      weeklyHours === p.hours
                        ? "border-blue-600 bg-blue-50"
                        : "border-neutral-200 bg-white hover:border-blue-200 hover:bg-blue-50/40"
                    )}
                  >
                    <div className="flex items-center justify-between">
                      <Clock className={cn("h-4 w-4", weeklyHours === p.hours ? "text-blue-600" : "text-neutral-400")} />
                      {weeklyHours === p.hours && <CheckCircle2 className="h-4 w-4 text-blue-600" />}
                    </div>
                    <p className="mt-2 font-semibold text-neutral-900">{p.label}</p>
                    <p className="text-sm text-neutral-500">{p.hours} hr/week</p>
                    <p className="text-xs text-neutral-400">{p.description}</p>
                  </button>
                ))}
              </div>

              <div className="flex items-center gap-3 rounded-xl border border-neutral-200 bg-white p-4">
                <label className="text-sm text-neutral-600 whitespace-nowrap">Custom:</label>
                <Input
                  type="number"
                  value={weeklyHours}
                  min={1}
                  max={100}
                  onChange={(e) => setWeeklyHours(Math.max(1, Math.min(100, parseInt(e.target.value) || 1)))}
                  className="w-24 text-center"
                />
                <span className="text-sm text-neutral-500">hours/week</span>
              </div>

              {error && (
                <p className="rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-sm text-red-600">
                  {error}
                </p>
              )}

              <div className="flex gap-3">
                <Button variant="outline" className="flex-1 gap-2" onClick={() => setStep(2)}>
                  <ArrowLeft className="h-4 w-4" />
                  Back
                </Button>
                <Button
                  className="flex-1 gap-2"
                  size="lg"
                  onClick={handleFinish}
                  disabled={saving}
                >
                  {saving ? "Saving…" : "Get Started"}
                  {!saving && <ArrowRight className="h-4 w-4" />}
                </Button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
