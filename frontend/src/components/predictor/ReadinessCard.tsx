"use client"

import { useEffect, useState } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { predictor } from "@/lib/api"

function UnvalidatedNote() {
  return (
    <p className="mt-4 border-t border-neutral-100 pt-3 text-xs text-neutral-400">
      Not validated against real USMLE outcomes. Use NBME self-assessments for a validated benchmark.
    </p>
  )
}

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

export function ReadinessCard() {
  const [data, setData] = useState<ReadinessData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    predictor
      .readiness()
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Readiness Prediction</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-neutral-400">Loading...</p>
        </CardContent>
      </Card>
    )
  }

  if (!data?.has_data) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Readiness Prediction</CardTitle>
          <CardDescription>
            Answer 20+ questions to unlock your readiness prediction
          </CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-neutral-400">
            {data ? `${data.total_attempts}/20 questions answered` : "Start practicing from the Q-Bank."}
          </p>
        </CardContent>
      </Card>
    )
  }

  const p = data.prediction!

  if (data.exam === "step_2_ck") {
    const score = p.predicted_score!
    const passing = 218
    const isPassing = score >= passing
    const pct = Math.min(100, ((score - 150) / (280 - 150)) * 100)

    return (
      <Card>
        <CardHeader>
          <CardTitle>Predicted Score</CardTitle>
          <CardDescription>Step 2 CK Readiness</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="text-center">
            <span className="text-4xl font-bold">{score}</span>
            <span className="ml-2 text-sm text-neutral-500">/ 280</span>
          </div>
          <div className="h-2.5 w-full overflow-hidden rounded-full bg-neutral-200">
            <div
              className={`h-2.5 rounded-full transition-all duration-500 ${
                isPassing ? "bg-green-500" : "bg-amber-500"
              }`}
              style={{ width: `${pct}%` }}
            />
          </div>
          <p
            className={`text-center text-sm font-medium ${
              isPassing ? "text-green-600" : "text-amber-600"
            }`}
          >
            {isPassing ? "Above passing threshold (218)" : "Below passing threshold (218)"}
          </p>
          <div className="space-y-2 text-sm text-neutral-500">
            <p>
              Confidence Interval:{" "}
              <span className="font-medium text-neutral-700">
                {p.confidence_interval[0]}–{p.confidence_interval[1]}
              </span>
            </p>
            {p.weak_areas.length > 0 && (
              <div>
                <p className="mb-1 font-medium text-neutral-700">Weak Areas:</p>
                <ul className="list-inside list-disc space-y-0.5">
                  {p.weak_areas.map((area) => (
                    <li key={area} className="text-xs capitalize text-red-600">
                      {area.replace(/_/g, " ")}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {p.weak_areas.length === 0 && (
              <p className="text-green-600">No weak areas detected. Keep it up!</p>
            )}
          </div>
          <UnvalidatedNote />
        </CardContent>
      </Card>
    )
  }

  const passProb = p.pass_probability!
  const barColor =
    passProb >= 70 ? "bg-green-500" : passProb >= 50 ? "bg-amber-500" : "bg-red-500"

  return (
    <Card>
      <CardHeader>
        <CardTitle>Pass Probability</CardTitle>
        <CardDescription>Step 1 Readiness</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="text-center">
          <span className="text-4xl font-bold">{passProb}%</span>
        </div>
        <div className="h-2.5 w-full overflow-hidden rounded-full bg-neutral-200">
          <div
            className={`h-2.5 rounded-full transition-all duration-500 ${barColor}`}
            style={{ width: `${passProb}%` }}
          />
        </div>
        <div className="space-y-2 text-sm text-neutral-500">
          <p>
            Confidence Interval:{" "}
            <span className="font-medium text-neutral-700">
              {p.confidence_interval[0]}% – {p.confidence_interval[1]}%
            </span>
          </p>
          {p.weak_areas.length > 0 && (
            <div>
              <p className="mb-1 font-medium text-neutral-700">Weak Areas:</p>
              <ul className="list-inside list-disc space-y-0.5">
                {p.weak_areas.map((area) => (
                  <li key={area} className="text-xs capitalize text-red-600">
                    {area.replace(/_/g, " ")}
                  </li>
                ))}
              </ul>
            </div>
          )}
          {p.weak_areas.length === 0 && (
            <p className="text-green-600">No weak areas detected. Keep it up!</p>
          )}
        </div>
        <UnvalidatedNote />
      </CardContent>
    </Card>
  )
}
