"use client"

import { useEffect, useState } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { predictor } from "@/lib/api"
import { ReadinessCard } from "@/components/predictor/ReadinessCard"
import { ScoreValidationForm } from "@/components/predictor/ScoreValidationForm"
import { AlertTriangle } from "lucide-react"

type ReadinessData = {
  exam: string | null
  has_data: boolean
  total_attempts: number
  prediction?: {
    pass_probability?: number
    predicted_score?: number
    confidence_interval: [number, number]
    questions_needed: number
    weak_areas: string[]
  }
}

export default function PredictorPage() {
  const [data, setData] = useState<ReadinessData | null>(null)

  useEffect(() => {
    predictor.readiness().then(setData).catch(() => {})
  }, [])

  return (
    <div className="mx-auto max-w-7xl space-y-8 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Readiness Predictor</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Estimated readiness based on your Q-Bank performance.
        </p>
      </div>

      <div className="flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800">
        <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-500" />
        <div>
          <span className="font-semibold">Early estimate — not clinically validated.</span>{" "}
          This prediction is based on a statistical model and has not been validated against
          real USMLE reported outcomes. Treat it as a rough directional guide only.
          Do not make exam-scheduling decisions based on this number alone.
          Official NBME self-assessments (CBSSA, UWSAs) are the validated benchmark.
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <ReadinessCard />
        </div>
        <div>
          <ScoreValidationForm />
        </div>
      </div>

      {data?.has_data && (
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Performance Breakdown</CardTitle>
              <CardDescription>System-level accuracy</CardDescription>
            </CardHeader>
            <CardContent>
              {data.prediction!.weak_areas.length > 0 ? (
                <ul className="space-y-2">
                  {data.prediction!.weak_areas.map((area) => (
                    <li
                      key={area}
                      className="flex items-center justify-between rounded-md border border-red-100 bg-red-50 px-3 py-2 text-sm"
                    >
                      <span className="capitalize text-red-700">
                        {area.replace(/_/g, " ")}
                      </span>
                      <span className="text-xs text-red-500">Needs Improvement</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-neutral-400">
                  No weak areas detected. Keep up the good work!
                </p>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Study Recommendations</CardTitle>
              <CardDescription>Based on your prediction</CardDescription>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-neutral-500">
                {data.prediction!.questions_needed > 0
                  ? `Answer at least ${data.prediction!.questions_needed} more questions to improve prediction accuracy.`
                  : "You have enough data for a reliable prediction. Focus on your weak areas listed above."}
              </p>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
