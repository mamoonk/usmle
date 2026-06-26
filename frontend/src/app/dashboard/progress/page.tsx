"use client"

import { useEffect, useState } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { questions } from "@/lib/api"

interface Stats {
  total_attempts: number
  correct_answers: number
  accuracy: number
}

export default function ProgressPage() {
  const [stats, setStats] = useState<Stats | null>(null)

  useEffect(() => {
    questions.stats().then(setStats).catch(() => {})
  }, [])

  return (
    <div className="mx-auto max-w-4xl space-y-6 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Progress</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Track your performance across systems and disciplines.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Performance Summary</CardTitle>
        </CardHeader>
        <CardContent>
          {stats && stats.total_attempts > 0 ? (
            <div className="grid gap-4 sm:grid-cols-3">
              <div className="rounded-lg border border-neutral-200 p-4 text-center">
                <p className="text-3xl font-bold text-blue-600">{stats.total_attempts}</p>
                <p className="mt-1 text-sm text-neutral-500">Questions</p>
              </div>
              <div className="rounded-lg border border-neutral-200 p-4 text-center">
                <p className="text-3xl font-bold text-green-600">{stats.correct_answers}</p>
                <p className="mt-1 text-sm text-neutral-500">Correct</p>
              </div>
              <div className="rounded-lg border border-neutral-200 p-4 text-center">
                <p className="text-3xl font-bold text-amber-600">{stats.accuracy}%</p>
                <p className="mt-1 text-sm text-neutral-500">Accuracy</p>
              </div>
            </div>
          ) : (
            <p className="text-sm text-neutral-400">
              No data yet. Answer some questions to see your progress.
            </p>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Weakness Analysis</CardTitle>
          <CardDescription>Coming soon — auto-identified gaps based on your answers.</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="rounded-md border border-dashed border-neutral-200 p-6 text-center text-sm text-neutral-400">
            Complete more questions across different systems to unlock weakness analysis.
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
