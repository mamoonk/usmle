"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { ccs } from "@/lib/api"
import { Stethoscope, Clock, AlertCircle, Play } from "lucide-react"

interface CcsCaseItem {
  id: string
  title: string
  presenting_complaint: string
  case_duration_minutes: number
}

export default function CcsHubPage() {
  const router = useRouter()
  const [cases, setCases] = useState<CcsCaseItem[]>([])
  const [loading, setLoading] = useState(true)
  const [starting, setStarting] = useState<string | null>(null)

  useEffect(() => {
    ccs.listCases().then((data) => {
      setCases(data.items || [])
    }).catch(() => {}).finally(() => setLoading(false))
  }, [])

  async function handleStartCase(caseId: string) {
    setStarting(caseId)
    try {
      const session = await ccs.startSession(caseId)
      router.push(`/dashboard/ccs/session/${session.id}`)
    } catch {
      setStarting(null)
    }
  }

  return (
    <div className="mx-auto max-w-5xl space-y-8 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">CCS Simulator</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Step 3 Clinical Case Simulation — manage patients in real-time.
        </p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-16">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-neutral-200 border-t-blue-600" />
        </div>
      ) : cases.length === 0 ? (
        <Card>
          <CardContent className="flex flex-col items-center gap-4 py-16">
            <Stethoscope className="h-12 w-12 text-neutral-300" />
            <p className="text-neutral-500">No CCS cases available yet.</p>
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          {cases.map((c) => (
            <Card key={c.id} className="flex flex-col">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="space-y-1">
                    <CardTitle className="text-lg">{c.title}</CardTitle>
                    <CardDescription className="line-clamp-2">
                      {c.presenting_complaint}
                    </CardDescription>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="flex flex-1 flex-col gap-4">
                <div className="flex items-center gap-4 text-sm text-neutral-500">
                  <span className="flex items-center gap-1">
                    <Clock className="h-4 w-4" />
                    {c.case_duration_minutes} min
                  </span>
                  <span className="flex items-center gap-1">
                    <AlertCircle className="h-4 w-4" />
                    Step 3 CCS
                  </span>
                </div>
                <Button
                  className="mt-auto w-full"
                  onClick={() => handleStartCase(c.id)}
                  disabled={starting === c.id}
                >
                  {starting === c.id ? (
                    <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
                  ) : (
                    <Play className="h-4 w-4" />
                  )}
                  Start Case
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
