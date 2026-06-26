"use client"

import { useEffect, useState } from "react"
import { useRouter } from "next/navigation"
import { Button } from "@/components/ui/button"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { questions } from "@/lib/api"

interface QuestionItem {
  id: string
  stem: string
  system: string
  discipline: string
  exam: string
  difficulty: string
}

export default function QuestionsPage() {
  const router = useRouter()
  const [items, setItems] = useState<QuestionItem[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    questions.list({ limit: 50 })
      .then((data) => {
        setItems(data.items || [])
        setTotal(data.total || 0)
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="mx-auto max-w-4xl space-y-6 p-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Q-Bank</h1>
          <p className="mt-1 text-sm text-neutral-500">
            {total} question{total !== 1 ? "s" : ""} available
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm">Filter</Button>
          <Button size="sm">Start Practice</Button>
        </div>
      </div>

      {loading ? (
        <p className="text-sm text-neutral-400">Loading questions...</p>
      ) : items.length === 0 ? (
        <Card>
          <CardContent className="flex flex-col items-center gap-4 py-12">
            <p className="text-sm text-neutral-400">
              No questions yet. Seed the database with sample questions to get started.
            </p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {items.map((q) => (
            <Card
              key={q.id}
              className="cursor-pointer transition-colors hover:border-neutral-300"
              onClick={() => router.push(`/dashboard/questions/${q.id}`)}
            >
              <CardHeader>
                <div className="flex items-start justify-between gap-4">
                  <div className="space-y-1">
                    <CardTitle className="text-sm font-medium leading-snug line-clamp-2">
                      {q.stem}
                    </CardTitle>
                    <div className="flex flex-wrap gap-2">
                      <span className="inline-block rounded-full bg-blue-50 px-2 py-0.5 text-xs font-medium text-blue-600">
                        {q.exam.replace("_", " ").toUpperCase()}
                      </span>
                      <span className="inline-block rounded-full bg-neutral-100 px-2 py-0.5 text-xs text-neutral-600">
                        {q.system.replace("_", " ")}
                      </span>
                      <span className="inline-block rounded-full bg-neutral-100 px-2 py-0.5 text-xs text-neutral-600">
                        {q.discipline.replace("_", " ")}
                      </span>
                      <span className={`inline-block rounded-full px-2 py-0.5 text-xs font-medium ${
                        q.difficulty === "easy" ? "bg-green-50 text-green-600" :
                        q.difficulty === "medium" ? "bg-yellow-50 text-yellow-600" :
                        "bg-red-50 text-red-600"
                      }`}>
                        {q.difficulty}
                      </span>
                    </div>
                  </div>
                </div>
              </CardHeader>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
