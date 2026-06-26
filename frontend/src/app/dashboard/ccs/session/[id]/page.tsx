"use client"

import { useEffect, useState, useRef } from "react"
import { useParams, useRouter } from "next/navigation"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { ccs } from "@/lib/api"
import {
  Clock, Heart, Activity, Thermometer, Wind, AlertTriangle,
  Send, CheckCircle, XCircle, Stethoscope, FlaskRound,
  Scan, Pill, Syringe, Users, DoorOpen, Trophy,
  FastForward, Loader2, FileText, ListOrdered,
} from "lucide-react"

type CcsStatus = "stable" | "worsening" | "critical" | "resolved"

interface VitalSigns {
  hr: number
  bp: string
  rr: number
  temp: number
  o2sat: number
}

interface CaseInfo {
  id: string
  title: string
  presenting_complaint: string
  history: string
  vital_signs: VitalSigns
  physical_exam: string
  case_duration_minutes: number
}

interface SessionAction {
  id: string
  action_type: string
  action_text: string
  time_elapsed_seconds: number
  is_correct: boolean
  created_at: string
  result_available_at_minutes: number | null
  result_text: string | null
}

interface SessionState {
  id: string
  case_id: string
  status: CcsStatus
  score: number
  started_at: string
  completed_at: string | null
  elapsed_seconds: number
  simulated_time_minutes: number
  current_vitals: VitalSigns | null
  case: CaseInfo | null
  actions: SessionAction[]
}

interface CompleteResult {
  session_id: string
  final_score: number
  status: CcsStatus
  total_actions: number
  correct_actions: number
  incorrect_actions: number
  time_taken_seconds: number
  expected_diagnosis: string
  diagnosis_matched: boolean
  breakdown: {
    base_score: number
    incorrect_action_penalty: number
    timely_action_bonus: number
    missed_critical_action_penalty: number
    time_bonus: number
    diagnosis_bonus: number
    final_score: number
  }
}

const STATUS_BG: Record<CcsStatus, string> = {
  stable: "bg-green-50 border-green-200 text-green-700",
  worsening: "bg-yellow-50 border-yellow-200 text-yellow-700",
  critical: "bg-red-50 border-red-200 text-red-700",
  resolved: "bg-blue-50 border-blue-200 text-blue-700",
}

const STATUS_DOT: Record<CcsStatus, string> = {
  stable: "bg-green-500",
  worsening: "bg-yellow-500",
  critical: "bg-red-500 animate-pulse",
  resolved: "bg-blue-500",
}

const ACTION_CATEGORIES = [
  { key: "imaging", label: "Imaging", icon: Scan },
  { key: "lab", label: "Labs", icon: FlaskRound },
  { key: "medication", label: "Medications", icon: Pill },
  { key: "procedure", label: "Procedures", icon: Syringe },
  { key: "consult", label: "Consults", icon: Users },
  { key: "disposition", label: "Disposition", icon: DoorOpen },
] as const

const QUICK_ORDERS: Record<string, string[]> = {
  imaging: [
    "CT head without contrast", "CT chest with contrast", "CT abdomen/pelvis with contrast",
    "CT pulmonary angiography (CTPA)", "Chest X-ray (portable)", "RUQ ultrasound",
    "Echocardiogram (transthoracic)", "V/Q scan", "MRI brain without contrast",
  ],
  lab: [
    "CBC with differential", "CMP", "Troponin I/T", "D-dimer", "BNP",
    "LFTs", "Lipase", "Blood cultures (2 sets)", "Urinalysis with microscopy",
    "PT/PTT/INR", "Fingerstick glucose", "Lactate", "CRP", "ESR",
    "Arterial blood gas (ABG)", "HbA1c", "Magnesium", "Phosphorus",
  ],
  medication: [
    "Aspirin 325mg PO/chewed", "Nitroglycerin 0.4mg SL", "Oxygen via NC",
    "IV fluids (normal saline)", "D50W 1 amp IV push", "Glucagon 1mg IM",
    "Vancomycin IV", "Piperacillin-tazobactam IV", "Ceftriaxone IV",
    "Metronidazole IV", "Enoxaparin (LMWH) SC", "Morphine 2mg IV",
    "Ketorolac 15mg IV", "Ondansetron 4mg IV", "Acetaminophen 650mg PO",
    "Insulin sliding scale", "NPO status", "D5NS maintenance fluids",
  ],
  procedure: [
    "12-lead ECG", "Bedside I&D of wound", "Wound culture (aerobic/anaerobic)",
    "Central line placement", "Intubation", "Chest tube insertion",
    "Lumbar puncture", "Paracentesis", "Arterial line placement",
  ],
  consult: [
    "Cardiology consult", "General surgery consult", "Infectious Disease consult",
    "Hematology consult", "GI consult", "Neurology consult",
    "ICU consult", "Vascular surgery consult", "Nephrology consult",
  ],
  disposition: [
    "Admit to floor (non-telemetry)", "Admit to telemetry", "Admit to ICU",
    "Discharge home with follow-up", "Transfer to higher level of care",
    "Observation status", "Admit to step-down unit",
  ],
}

const ADVANCE_OPTIONS = [
  { label: "+15 min", minutes: 15 },
  { label: "+1 hr", minutes: 60 },
  { label: "+4 hr", minutes: 240 },
  { label: "+1 day", minutes: 1440 },
]

function formatSimTime(minutes: number): string {
  if (minutes < 60) return `${minutes}m`
  const h = Math.floor(minutes / 60)
  const m = minutes % 60
  return m > 0 ? `${h}h ${m}m` : `${h}h`
}

export default function CcsSessionPage() {
  const params = useParams<{ id: string }>()
  const router = useRouter()
  const [session, setSession] = useState<SessionState | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [actionType, setActionType] = useState("order")
  const [actionText, setActionText] = useState("")
  const [submitting, setSubmitting] = useState(false)
  const [advancing, setAdvancing] = useState(false)
  const [completing, setCompleting] = useState(false)
  const [result, setResult] = useState<CompleteResult | null>(null)
  const [selectedCategory, setSelectedCategory] = useState<string | null>(null)
  const [searchQuery, setSearchQuery] = useState("")
  const [activeTab, setActiveTab] = useState<"orders" | "results">("orders")
  const [newResultIds, setNewResultIds] = useState<Set<string>>(new Set())

  useEffect(() => {
    if (!params.id) return
    loadSession()
  }, [params.id])

  function loadSession() {
    setLoading(true)
    ccs.getSession(params.id).then((data) => {
      setSession(data as SessionState)
    }).catch(() => {
      setError("Failed to load session")
    }).finally(() => setLoading(false))
  }

  const caseData = session?.case
  const vitals = session?.current_vitals || caseData?.vital_signs
  const simTime = session?.simulated_time_minutes ?? 0
  const maxMinutes = caseData ? caseData.case_duration_minutes : 25

  const pendingActions = (session?.actions ?? []).filter(
    (a) => a.result_available_at_minutes !== null && (
      a.result_text === null || a.result_available_at_minutes > simTime
    )
  )
  const resultedActions = (session?.actions ?? []).filter(
    (a) => a.result_text !== null && a.result_available_at_minutes !== null
      && a.result_available_at_minutes <= simTime
  )

  async function handleSubmitAction() {
    if (!actionText.trim() || submitting || session?.completed_at) return
    setSubmitting(true)
    try {
      const updated = await ccs.submitAction(session!.id, actionType, actionText.trim())
      setSession(updated as SessionState)
      setActionText("")
      setSearchQuery("")
      setSelectedCategory(null)
    } catch {
      setError("Failed to submit action")
    } finally {
      setSubmitting(false)
    }
  }

  async function handleAdvanceTime(minutes: number) {
    if (advancing || session?.completed_at) return
    setAdvancing(true)
    try {
      const res = await ccs.advanceTime(session!.id, minutes)
      // Mark newly arrived results
      if (res.new_results.length > 0) {
        setNewResultIds(new Set(res.new_results.map((r: any) => r.id)))
        setActiveTab("results")
        setTimeout(() => setNewResultIds(new Set()), 5000)
      }
      // Reload full session state to get updated actions
      const updated = await ccs.getSession(session!.id)
      setSession({ ...(updated as SessionState), current_vitals: res.current_vitals as any, status: res.status as CcsStatus, simulated_time_minutes: res.simulated_time_minutes })
    } catch {
      setError("Failed to advance time")
    } finally {
      setAdvancing(false)
    }
  }

  async function handleCompleteCase() {
    if (completing) return
    setCompleting(true)
    try {
      const res = await ccs.completeCase(session!.id)
      setResult(res as CompleteResult)
    } catch {
      setError("Failed to complete case")
    } finally {
      setCompleting(false)
    }
  }

  const filteredOrders = selectedCategory
    ? (QUICK_ORDERS[selectedCategory] || []).filter((o) =>
        o.toLowerCase().includes(searchQuery.toLowerCase())
      )
    : []

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
      </div>
    )
  }

  if (error || !session) {
    return (
      <div className="mx-auto max-w-md p-6 text-center">
        <p className="text-red-600">{error || "Session not found"}</p>
        <Button className="mt-4" variant="outline" onClick={() => router.push("/dashboard/ccs")}>
          Back to CCS
        </Button>
      </div>
    )
  }

  if (result) {
    return (
      <div className="mx-auto max-w-2xl space-y-6 p-6">
        <Card>
          <CardHeader className="text-center">
            <div className="mx-auto mb-2 flex h-16 w-16 items-center justify-center rounded-full bg-blue-100">
              <Trophy className="h-8 w-8 text-blue-600" />
            </div>
            <h2 className="text-2xl font-bold">Case Complete</h2>
            <p className="text-sm text-neutral-500">
              {result.status === "resolved" ? "Patient condition resolved." : `Final status: ${result.status}`}
            </p>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="text-center">
              <span className="text-5xl font-bold text-blue-600">{result.final_score}</span>
              <span className="text-lg text-neutral-500"> / 300</span>
            </div>
            <div className="grid grid-cols-2 gap-3 text-sm">
              <div className="rounded-lg border border-green-200 bg-green-50 p-3 text-center">
                <p className="text-xs text-green-600">Correct Actions</p>
                <p className="text-xl font-bold text-green-700">{result.correct_actions}</p>
              </div>
              <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-center">
                <p className="text-xs text-red-600">Incorrect Actions</p>
                <p className="text-xl font-bold text-red-700">{result.incorrect_actions}</p>
              </div>
            </div>
            <div className="rounded-lg border bg-neutral-50 p-4">
              <p className="text-sm font-medium">Expected Diagnosis</p>
              <p className="mt-1 text-sm text-neutral-600">{result.expected_diagnosis}</p>
              {result.diagnosis_matched ? (
                <p className="mt-1 flex items-center gap-1 text-sm text-green-600">
                  <CheckCircle className="h-4 w-4" /> Diagnosis matched (+50 pts)
                </p>
              ) : (
                <p className="mt-1 flex items-center gap-1 text-sm text-amber-600">
                  <XCircle className="h-4 w-4" /> Diagnosis not entered
                </p>
              )}
            </div>
            <div className="space-y-1 rounded-lg border p-3 text-xs">
              {[
                { label: "Base Score", value: `+${result.breakdown.base_score}`, color: "" },
                result.breakdown.timely_action_bonus > 0 && { label: "Timely Action Bonus", value: `+${result.breakdown.timely_action_bonus}`, color: "text-green-600" },
                result.breakdown.diagnosis_bonus > 0 && { label: "Diagnosis Bonus", value: `+${result.breakdown.diagnosis_bonus}`, color: "text-blue-600" },
                result.breakdown.time_bonus > 0 && { label: "Time Bonus", value: `+${result.breakdown.time_bonus}`, color: "text-indigo-600" },
                result.breakdown.incorrect_action_penalty > 0 && { label: "Incorrect Penalty", value: `-${result.breakdown.incorrect_action_penalty}`, color: "text-red-600" },
                result.breakdown.missed_critical_action_penalty > 0 && { label: "Missed Critical Penalty", value: `-${result.breakdown.missed_critical_action_penalty}`, color: "text-red-600" },
              ].filter(Boolean).map((row: any, i) => (
                <div key={i} className={`flex justify-between ${row.color}`}>
                  <span>{row.label}</span>
                  <span className="font-medium">{row.value}</span>
                </div>
              ))}
              <div className="flex justify-between border-t pt-1 font-bold">
                <span>Final Score</span>
                <span>{result.breakdown.final_score}</span>
              </div>
            </div>
            <Button className="w-full" onClick={() => router.push("/dashboard/ccs")}>
              Back to CCS Hub
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="flex h-[calc(100vh-3.5rem)] flex-col">
      {/* Top bar */}
      <div className={`flex items-center justify-between border-b px-4 py-2 ${session.status === "critical" ? "bg-red-50" : "bg-white"}`}>
        <div className="flex items-center gap-3">
          <span className="text-sm font-medium text-neutral-700">{caseData?.title}</span>
          <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${STATUS_BG[session.status]}`}>
            <span className={`h-1.5 w-1.5 rounded-full ${STATUS_DOT[session.status]}`} />
            {session.status}
          </span>
        </div>
        <div className="flex items-center gap-4">
          <span className="text-sm text-neutral-500">
            Score: <span className="font-bold text-neutral-900">{session.score}</span>
          </span>
          {/* Simulated case clock */}
          <span className={`flex items-center gap-1 text-sm font-mono ${simTime >= maxMinutes ? "font-bold text-red-600" : "text-neutral-500"}`}>
            <Clock className="h-4 w-4" />
            {formatSimTime(simTime)} / {maxMinutes}m
          </span>
          <Button
            variant="destructive"
            size="sm"
            onClick={handleCompleteCase}
            disabled={completing || !!session.completed_at}
          >
            {completing ? "Calculating…" : "End Case"}
          </Button>
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden">
        {/* Left panel: patient info */}
        <div className="flex w-[400px] shrink-0 flex-col overflow-y-auto border-r bg-neutral-50">
          {caseData && (
            <>
              <div className="border-b bg-white p-4">
                <p className="text-[10px] font-semibold uppercase tracking-wider text-neutral-400">Presenting Complaint</p>
                <p className="mt-1 text-sm text-neutral-900">{caseData.presenting_complaint}</p>
              </div>

              {/* Vitals — live */}
              <div className="border-b bg-white p-3">
                <p className="mb-2 text-[10px] font-semibold uppercase tracking-wider text-neutral-400">Vital Signs</p>
                <div className="grid grid-cols-5 gap-2">
                  {[
                    { icon: Heart, val: vitals?.hr, unit: "HR", color: "text-red-500" },
                    { icon: Activity, val: vitals?.bp, unit: "BP", color: "text-blue-500" },
                    { icon: Wind, val: vitals?.rr, unit: "RR", color: "text-cyan-500" },
                    { icon: Thermometer, val: vitals?.temp ? `${vitals.temp}°` : "—", unit: "Temp", color: "text-amber-500" },
                    { icon: null, val: vitals?.o2sat ? `${vitals.o2sat}%` : "—", unit: "SpO₂", color: (vitals?.o2sat ?? 99) < 92 ? "text-red-600 font-bold" : "text-blue-600" },
                  ].map(({ icon: Icon, val, unit, color }) => (
                    <div key={unit} className="text-center">
                      {Icon && <Icon className={`mx-auto h-4 w-4 ${color}`} />}
                      {!Icon && <span className={`mx-auto flex h-4 w-4 items-center justify-center text-[10px] font-bold ${color}`}>O₂</span>}
                      <p className={`mt-1 text-sm font-bold ${color}`}>{val ?? "—"}</p>
                      <p className="text-[9px] text-neutral-400">{unit}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="border-b bg-white p-4">
                <p className="text-[10px] font-semibold uppercase tracking-wider text-neutral-400">History</p>
                <p className="mt-1 whitespace-pre-wrap text-sm text-neutral-700">{caseData.history}</p>
              </div>

              <div className="border-b bg-white p-4">
                <p className="text-[10px] font-semibold uppercase tracking-wider text-neutral-400">Physical Exam</p>
                <p className="mt-1 whitespace-pre-wrap text-sm text-neutral-700">{caseData.physical_exam}</p>
              </div>
            </>
          )}

          {/* Action log */}
          <div className="flex-1 p-4">
            <p className="text-[10px] font-semibold uppercase tracking-wider text-neutral-400">Order Log</p>
            <div className="mt-2 space-y-1.5">
              {session.actions.length === 0 ? (
                <p className="text-xs text-neutral-400">No orders placed yet.</p>
              ) : (
                [...session.actions].reverse().map((a) => {
                  const isPending = a.result_available_at_minutes !== null
                    && a.result_available_at_minutes > simTime
                  const hasResult = a.result_text !== null
                    && a.result_available_at_minutes !== null
                    && a.result_available_at_minutes <= simTime
                  return (
                    <div
                      key={a.id}
                      className={`rounded-md border p-2 text-xs ${
                        a.is_correct ? "border-green-100 bg-green-50" : "border-red-100 bg-red-50"
                      }`}
                    >
                      <div className="flex items-start justify-between gap-1">
                        <div className="flex items-center gap-1 min-w-0">
                          {a.is_correct
                            ? <CheckCircle className="h-3 w-3 shrink-0 text-green-600" />
                            : <XCircle className="h-3 w-3 shrink-0 text-red-600" />}
                          <span className={`truncate ${a.is_correct ? "text-green-800" : "text-red-800"}`}>
                            {a.action_text}
                          </span>
                        </div>
                        <div className="flex shrink-0 items-center gap-1">
                          {isPending && (
                            <span className="rounded bg-yellow-100 px-1 text-[9px] font-medium text-yellow-700">
                              ~{a.result_available_at_minutes}m
                            </span>
                          )}
                          {hasResult && (
                            <span className="rounded bg-blue-100 px-1 text-[9px] font-medium text-blue-700">
                              RESULTED
                            </span>
                          )}
                        </div>
                      </div>
                    </div>
                  )
                })
              )}
            </div>
          </div>
        </div>

        {/* Right panel: order entry + results */}
        <div className="flex flex-1 flex-col">
          {session.completed_at ? (
            <div className="flex flex-1 items-center justify-center">
              <div className="text-center">
                <p className="text-lg font-medium text-neutral-500">Case ended</p>
                <Button className="mt-4" onClick={handleCompleteCase}>View Results</Button>
              </div>
            </div>
          ) : (
            <>
              {/* Tab bar + advance time */}
              <div className="flex items-center justify-between border-b bg-neutral-50 px-3 py-2">
                <div className="flex gap-1">
                  <button
                    onClick={() => setActiveTab("orders")}
                    className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                      activeTab === "orders" ? "bg-blue-600 text-white" : "text-neutral-600 hover:bg-neutral-200"
                    }`}
                  >
                    <ListOrdered className="h-3.5 w-3.5" />
                    Order Entry
                  </button>
                  <button
                    onClick={() => setActiveTab("results")}
                    className={`relative flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                      activeTab === "results" ? "bg-blue-600 text-white" : "text-neutral-600 hover:bg-neutral-200"
                    }`}
                  >
                    <FileText className="h-3.5 w-3.5" />
                    Results
                    {resultedActions.length > 0 && (
                      <span className={`ml-0.5 rounded-full px-1.5 py-0.5 text-[9px] font-bold ${
                        activeTab === "results" ? "bg-white text-blue-600" : "bg-blue-600 text-white"
                      }`}>
                        {resultedActions.length}
                      </span>
                    )}
                    {newResultIds.size > 0 && activeTab !== "results" && (
                      <span className="absolute -right-1 -top-1 h-2.5 w-2.5 rounded-full bg-green-500" />
                    )}
                  </button>
                </div>

                {/* Advance time */}
                <div className="flex items-center gap-1.5">
                  <FastForward className="h-3.5 w-3.5 text-neutral-400" />
                  <span className="text-xs text-neutral-500">Advance:</span>
                  {ADVANCE_OPTIONS.map((opt) => (
                    <button
                      key={opt.minutes}
                      onClick={() => handleAdvanceTime(opt.minutes)}
                      disabled={advancing || !!session.completed_at}
                      className="rounded-md border border-neutral-200 bg-white px-2 py-1 text-xs font-medium text-neutral-700 transition-colors hover:border-blue-300 hover:bg-blue-50 disabled:opacity-40"
                    >
                      {advancing ? <Loader2 className="h-3 w-3 animate-spin" /> : opt.label}
                    </button>
                  ))}
                </div>
              </div>

              {activeTab === "orders" && (
                <>
                  {/* Category tabs */}
                  <div className="flex gap-1 border-b bg-neutral-50 px-2 py-1.5">
                    {ACTION_CATEGORIES.map((cat) => {
                      const Icon = cat.icon
                      const isActive = selectedCategory === cat.key
                      return (
                        <button
                          key={cat.key}
                          onClick={() => setSelectedCategory(isActive ? null : cat.key)}
                          className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                            isActive ? "bg-neutral-800 text-white" : "text-neutral-600 hover:bg-neutral-200"
                          }`}
                        >
                          <Icon className="h-3.5 w-3.5" />
                          {cat.label}
                        </button>
                      )
                    })}
                  </div>

                  <div className="flex-1 overflow-y-auto p-4">
                    {selectedCategory ? (
                      <div className="space-y-2">
                        <div className="sticky top-0 bg-white pb-2">
                          <Input
                            placeholder="Search orders…"
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            className="h-8 text-sm"
                          />
                        </div>
                        <div className="grid grid-cols-1 gap-1">
                          {filteredOrders.map((order) => (
                            <button
                              key={order}
                              onClick={() => setActionText(order)}
                              className={`rounded-md border px-3 py-2 text-left text-sm transition-colors ${
                                actionText === order
                                  ? "border-blue-300 bg-blue-50 text-blue-700"
                                  : "border-neutral-200 text-neutral-700 hover:border-blue-200 hover:bg-blue-50"
                              }`}
                            >
                              {order}
                            </button>
                          ))}
                        </div>
                      </div>
                    ) : (
                      <div className="flex h-full items-center justify-center">
                        <div className="text-center text-neutral-400">
                          <Stethoscope className="mx-auto h-8 w-8" />
                          <p className="mt-2 text-sm">Select an order category, or type below.</p>
                          {pendingActions.length > 0 && (
                            <p className="mt-3 text-xs text-yellow-600">
                              {pendingActions.length} pending result{pendingActions.length > 1 ? "s" : ""} — advance time to receive them.
                            </p>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                </>
              )}

              {activeTab === "results" && (
                <div className="flex-1 overflow-y-auto p-4 space-y-3">
                  {resultedActions.length === 0 && pendingActions.length === 0 ? (
                    <div className="flex h-full items-center justify-center text-center text-neutral-400">
                      <div>
                        <FileText className="mx-auto h-8 w-8" />
                        <p className="mt-2 text-sm">No results yet. Order labs/imaging, then advance time.</p>
                      </div>
                    </div>
                  ) : (
                    <>
                      {pendingActions.length > 0 && (
                        <div className="rounded-lg border border-yellow-200 bg-yellow-50 p-3">
                          <p className="mb-1.5 text-xs font-semibold text-yellow-800">Pending ({pendingActions.length})</p>
                          {pendingActions.map((a) => (
                            <div key={a.id} className="flex items-center justify-between text-xs text-yellow-700">
                              <span>{a.action_text}</span>
                              <span className="font-mono text-[10px]">ready at {a.result_available_at_minutes}m</span>
                            </div>
                          ))}
                        </div>
                      )}
                      {resultedActions.map((a) => (
                        <div
                          key={a.id}
                          className={`rounded-lg border p-3 ${
                            newResultIds.has(a.id)
                              ? "border-green-300 bg-green-50 shadow-sm"
                              : "border-neutral-200 bg-white"
                          }`}
                        >
                          <div className="mb-2 flex items-center justify-between">
                            <p className="text-xs font-semibold text-neutral-700">{a.action_text}</p>
                            {newResultIds.has(a.id) && (
                              <span className="rounded-full bg-green-600 px-2 py-0.5 text-[9px] font-bold text-white">NEW</span>
                            )}
                          </div>
                          <pre className="whitespace-pre-wrap text-xs leading-relaxed text-neutral-600 font-mono">
                            {a.result_text}
                          </pre>
                        </div>
                      ))}
                    </>
                  )}
                </div>
              )}

              {/* Order entry bar */}
              <div className="border-t bg-white p-3">
                <div className="flex gap-2">
                  <select
                    value={actionType}
                    onChange={(e) => setActionType(e.target.value)}
                    className="rounded-md border border-neutral-200 bg-white px-2 py-2 text-sm"
                  >
                    <option value="order">Order</option>
                    <option value="diagnosis">Diagnosis</option>
                    <option value="procedure">Procedure</option>
                    <option value="consult">Consult</option>
                    <option value="medication">Medication</option>
                    <option value="lab">Lab</option>
                    <option value="imaging">Imaging</option>
                  </select>
                  <Input
                    placeholder="Type an order or select above…"
                    value={actionText}
                    onChange={(e) => setActionText(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" && !e.shiftKey) {
                        e.preventDefault()
                        handleSubmitAction()
                      }
                    }}
                    className="flex-1"
                    disabled={submitting}
                  />
                  <Button
                    size="icon"
                    onClick={handleSubmitAction}
                    disabled={!actionText.trim() || submitting}
                  >
                    {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                  </Button>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
