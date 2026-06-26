"use client"

import { useEffect, useState } from "react"
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "@/components/ui/card"
import { questions } from "@/lib/api"
import { BookOpen, Target, Brain, TrendingUp } from "lucide-react"

interface Stats {
  total_attempts: number
  correct_answers: number
  accuracy: number
}

export default function DashboardPage() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [recentQuestions, setRecentQuestions] = useState<any[]>([])

  useEffect(() => {
    questions.stats().then(setStats).catch(() => {})
    questions.list({ limit: 5 }).then((data) => setRecentQuestions(data.items || [])).catch(() => {})
  }, [])

  return (
    <div className="mx-auto max-w-7xl space-y-8 p-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Welcome back. Here&apos;s your study overview.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Questions Done</CardTitle>
            <Brain className="h-4 w-4 text-neutral-400" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{stats?.total_attempts ?? 0}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Accuracy</CardTitle>
            <Target className="h-4 w-4 text-neutral-400" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{stats?.accuracy ?? 0}%</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Correct</CardTitle>
            <TrendingUp className="h-4 w-4 text-neutral-400" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{stats?.correct_answers ?? 0}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-neutral-500">Study Sessions</CardTitle>
            <BookOpen className="h-4 w-4 text-neutral-400" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">0</p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Recent Questions</CardTitle>
          </CardHeader>
          <CardContent>
            {Array.isArray(recentQuestions) && recentQuestions.length > 0 ? (
              <ul className="space-y-3">
                {recentQuestions.slice(0, 5).map((q, i) => (
                  <li key={q.id || i} className="rounded-md border border-neutral-100 p-3 text-sm">
                    <p className="line-clamp-2 text-neutral-700">
                      {q.stem}
                    </p>
                    <span className="mt-1 inline-block text-xs text-neutral-400">
                      {q.system} &middot; {q.discipline}
                    </span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-neutral-400">
                No questions attempted yet. Start practicing from the Q-Bank.
              </p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Study Plan</CardTitle>
            <CardDescription>Target &amp; progress</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="rounded-md border border-dashed border-neutral-200 p-6 text-center text-sm text-neutral-400">
              Set your target exam and test date to get a personalized study schedule.
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
